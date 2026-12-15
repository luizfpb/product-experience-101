"""Cruzar descobertas, inventário e evidências locais sem inferir qualidade visual.

Uso simples, sobre o inventário declarado:
  python cobertura.py INVENTARIO.json EVIDENCIAS.json

Modo integral, que confronta o inventário com descobertas independentes:
  python cobertura.py INVENTARIO.json EVIDENCIAS.json --completo \\
      --descobertas CODIGO.json NAVEGACAO.json --base INVENTARIO-BASE.json \\
      [--modo implementacao|previa|auditoria] [--json]

Saída 0 para registros consistentes no modo pedido, 1 para trabalho incompleto,
2 para entrada inválida. O código 0 descreve os registros. Não mede qualidade
nem prova que os testes descritos foram executados.
"""
import argparse
from difflib import SequenceMatcher
import hashlib
import json
from pathlib import Path
import re
import sys

import imagens

ESTADOS = ("pendente", "bloqueada", "previa", "verificada", "auditada")
DECISOES = ("redesenhada", "integrada", "mantida", "nova")
MODOS = ("implementacao", "previa", "auditoria")
UNIDADES = ("tela", "variante", "jornada")
EXEMPLOS = {"...", "todo", "ok", "n/a", "sim", "lorem ipsum", "-", "exemplo"}
ESTRUTURA = {"codigo", "build", "tipos"}
ACEITOS = {"implementacao": {"verificada"}, "previa": {"previa", "verificada", "planejada"},
           "auditoria": {"auditada", "previa", "verificada"}}
SEM_ESPACO = re.compile("[฀-๿぀-ヿ㐀-鿿가-힯]")
DINAMICO = re.compile(r"\[[^\]]+\]|:[\w-]+\??|\{[\w-]+\}|\$[\w-]*|\*")
RESTO = re.compile(r"\[\[?\.\.\.[^\]]+\]\]?|\*|\$")


class Incompleto(Exception):
    """O registro é legível, mas ainda não sustenta a decisão declarada."""


def campo(row, chave):
    item = row.get(chave)
    if not isinstance(item, str) or item.strip().lower() in EXEMPLOS | {""}:
        raise ValueError("campo inválido ou vazio: " + chave)
    return item.strip()


def texto(row, chave):
    """Exigir texto específico. Marcadores curtos e genéricos não sustentam uma decisão."""
    try:
        item = campo(row, chave)
    except ValueError:
        raise Incompleto("falta " + chave) from None
    if len(item) < 20 or (len(item.split()) < 4 and not SEM_ESPACO.search(item)):
        raise Incompleto(chave + " genérico demais para esta superfície")
    return item


def normal(valor):
    return re.sub(r"\W+", " ", valor.lower()).strip()


def ler_json(arquivo):
    return json.loads(arquivo.read_text(encoding="utf-8-sig"))


def ler_lista(arquivo):
    dados = ler_json(arquivo)
    if not isinstance(dados, list) or any(not isinstance(i, dict) for i in dados):
        raise ValueError(f"{arquivo.name} precisa ser uma lista de objetos")
    return dados


def ler_inventario(arquivo):
    dados = ler_json(arquivo)
    if isinstance(dados, list):
        dados = {"superficies": dados}
    linhas = dados.get("superficies") if isinstance(dados, dict) else None
    if not isinstance(linhas, list) or any(not isinstance(i, dict) for i in linhas):
        raise ValueError(f"{arquivo.name} precisa ser uma lista de objetos ou um objeto com superficies")
    return dados


def lista_de_textos(item, chave, dono):
    valor = item.get(chave, [])
    if not isinstance(valor, list) or any(not isinstance(v, str) or not v.strip() for v in valor):
        raise ValueError(f"{chave} deve ser uma lista de textos: {dono}")
    return [v.strip() for v in valor]


def validar_inventario(inv):
    itens, pares = {}, {}
    for item in inv["superficies"]:
        chave = campo(item, "id")
        if chave in itens:
            raise ValueError("id repetido: " + chave)
        for k in ("tela", "entrada", "perfil", "estado", "tarefa"):
            campo(item, k)
        telas = item.get("dispositivos")
        if (
            not isinstance(telas, list)
            or not telas
            or any(
                not isinstance(d, str) or d.strip().lower() in EXEMPLOS | {""} or d.strip() != d
                for d in telas
            )
            or len(telas) != len(set(telas))
        ):
            raise ValueError("dispositivos inválidos ou repetidos: " + chave)
        if not isinstance(item.get("nova", False), bool):
            raise ValueError("nova deve ser um booleano")
        if item.get("tipo", "tela") not in UNIDADES:
            raise ValueError("tipo deve ser tela, variante ou jornada: " + chave)
        for k in ("descobertas", "entradas_cobertas", "acoes", "passos"):
            lista_de_textos(item, k, chave)
        for k, rotulo in (("inaplicaveis", "dispositivo"), ("equivalencias", "variacao"), ("acoes_removidas", "acao")):
            extras = item.get(k, [])
            if not isinstance(extras, list) or any(not isinstance(e, dict) for e in extras):
                raise ValueError(f"{k} deve ser uma lista de objetos: {chave}")
            for extra in extras:
                campo(extra, rotulo)
                campo(extra, "motivo")
        itens[chave] = item
        for dispositivo in telas:
            pares[(chave, dispositivo)] = None
    if not pares:
        raise ValueError("inventário vazio")
    for chave, item in itens.items():
        tipo = item.get("tipo", "tela")
        if tipo == "variante" and item.get("variante_de") not in itens:
            raise ValueError("variante sem tela de origem conhecida: " + chave)
        if tipo == "jornada" and (len(item.get("passos", [])) < 2 or any(p not in itens for p in item["passos"])):
            raise ValueError("jornada precisa de dois ou mais passos existentes: " + chave)
    return itens, pares


def familia(itens, chave):
    return itens[chave].get("variante_de") or chave


class Capturas:
    """Identificar capturas pelos pixels. Sem decodificação, recorrer aos bytes e avisar."""

    def __init__(self, pasta):
        self.pasta, self.vistas, self.sem_pixels = pasta, {}, set()

    def ler(self, nome):
        alvo = (self.pasta / nome).resolve()
        if self.pasta not in alvo.parents or Path(nome).is_absolute() or alvo.suffix.lower() != ".png":
            raise ValueError("use uma captura PNG dentro da pasta de evidências")
        if alvo not in self.vistas:
            info, digest, motivo = imagens.identidade(alvo)
            if digest is None:
                self.sem_pixels.add(nome)
            self.vistas[alvo] = digest or "bytes:" + info["bytes"]
        return self.vistas[alvo]


def revisoes(inv, pasta):
    """Resolver o estado atual de cada item compartilhado: texto manual ou digest de arquivos."""
    saida = {}
    declarados = inv.get("compartilhados", {})
    if not isinstance(declarados, dict):
        raise ValueError("compartilhados deve ser um objeto de id para revisão")
    for nome, valor in declarados.items():
        if isinstance(valor, str) and valor.strip():
            saida[nome] = valor.strip()
        elif isinstance(valor, dict) and isinstance(valor.get("arquivos"), list) and valor["arquivos"]:
            soma = hashlib.sha256()
            for rel in sorted(valor["arquivos"]):
                alvo = pasta / rel
                if not isinstance(rel, str) or not alvo.is_file():
                    raise ValueError(f"arquivo compartilhado ausente em {nome}: {rel}")
                soma.update(rel.encode("utf-8") + b"\0" + alvo.read_bytes().replace(b"\r\n", b"\n"))
            saida[nome] = soma.hexdigest()[:12]
        else:
            raise ValueError("compartilhado sem revisão nem arquivos: " + nome)
    return saida


def avaliar(k, row, item, ctx):
    """Classificar um par. ValueError marca registro inválido. Devolve um dicionário de situação."""
    estrito, faltas = ctx["estrito"], []

    def exigir(origem, chave):
        try:
            return texto(origem, chave)
        except Incompleto as erro:
            faltas.append(str(erro))
            return ""

    status = campo(row, "status")
    if status not in ESTADOS:
        raise ValueError("status desconhecido")
    saida = {"situacao": status, "decisao": row.get("decisao"), "faltas": faltas, "motivo": ""}
    if status in ("pendente", "bloqueada"):
        saida["motivo"] = campo(row, "motivo")
        if status == "pendente" and row.get("decisao") in DECISOES:
            saida["situacao"] = "planejada"
        return saida
    vencidas = [n for n, rev in ctx["revisoes"].items() if (row.get("dependencias") or {}).get(n) != rev]
    if status == "auditada":
        if campo(row, "inspecao") not in ("renderizada", "codigo"):
            raise ValueError("inspecao deve ser renderizada ou codigo")
        achados = row.get("achados", [])
        if not isinstance(achados, list) or any(not isinstance(a, str) or not a.strip() for a in achados):
            raise ValueError("achados deve ser uma lista de textos")
        if not achados:
            exigir(row, "sem_achados")
        if row.get("captura"):
            ctx["capturas"].ler(campo(row, "captura"))
        saida["inspecao"] = row["inspecao"]
    else:
        decisao = campo(row, "decisao")
        if decisao not in DECISOES or (decisao == "nova") != item.get("nova", False):
            raise ValueError("decisão incompatível com o inventário")
        for coluna in ("destino", "mudanca", "teste", "revisao"):
            campo(row, coluna)
        depois = ctx["capturas"].ler(campo(row, "depois"))
        if decisao != "nova":
            antes = ctx["capturas"].ler(campo(row, "antes"))
            if depois == antes and decisao != "mantida":
                raise ValueError("imagens idênticas para uma alteração: os pixels não mudaram")
        if decisao == "mantida":
            campo(row, "justificativa")
        if depois in ctx["aparelhos"] and ctx["aparelhos"][depois] != k[1]:
            raise ValueError("mesma captura final em dispositivos diferentes")
        ctx["aparelhos"][depois] = k[1]
        if depois in ctx["hashes"]:
            campo(row, "reuso")
            ctx["notas"].append(f"Revisar evidência compartilhada: {'/'.join(k)} {ctx['hashes'][depois]}")
        else:
            ctx["hashes"][depois] = "/".join(k)
        if estrito:
            if decisao == "mantida":
                for chave in ("justificativa", "alternativa"):
                    exigir(row, chave)
                if normal(str(row.get("justificativa", ""))) == normal(str(row.get("alternativa", ""))):
                    faltas.append("justificativa e alternativa precisam ser textos distintos")
            elif decisao == "redesenhada":
                for chave in ("problema", "mudanca", "teste"):
                    exigir(row, chave)
            elif decisao == "nova":
                exigir(row, "necessidade")
            else:
                destinos = row.get("acoes_destino")
                acoes = item.get("acoes", [])
                if not acoes:
                    faltas.append("superfície integrada sem acoes no inventário")
                if not isinstance(destinos, dict):
                    destinos = {}
                sem = [a for a in acoes if not isinstance(destinos.get(a), str) or not destinos[a].strip()]
                if sem:
                    faltas.append("ações sem destino no novo fluxo: " + ", ".join(sem))
    if estrito:
        abertos = row.get("abertos", [])
        if not isinstance(abertos, list):
            raise ValueError("abertos deve ser uma lista")
        if abertos and status == "verificada":
            faltas.append(f"{len(abertos)} falha(s) aberta(s) em registro verificado")
    if vencidas:
        saida["situacao"] = "vencida"
        anotadas = row.get("dependencias") or {}
        mudou = [n for n in vencidas if n in anotadas]
        saida["motivo"] = "; ".join(filter(None, [
            mudou and "mudou depois da verificação: " + ", ".join(mudou),
            len(mudou) < len(vencidas) and "sem revisão anotada em dependencias: "
            + ", ".join(n for n in vencidas if n not in anotadas)]))
    elif faltas:
        saida["situacao"] = "incompleta"
    return saida


def ler_fonte(arquivo):
    dados = ler_json(arquivo)
    if not (isinstance(dados, dict) and isinstance(dados.get("fonte"), dict) and isinstance(dados.get("itens"), list)):
        raise ValueError(f"{arquivo.name} não é um arquivo de descobertas (esperado: fonte e itens). "
                         "Um inventário não serve como fonte")
    fonte = {k: campo(dados["fonte"], k) for k in ("id", "tipo", "metodo")}
    itens = {}
    for item in dados["itens"]:
        if not isinstance(item, dict):
            raise ValueError(f"item inválido em {arquivo.name}")
        chave = campo(item, "chave")
        campo(item, "localizador")
        if ":" not in chave or chave in itens:
            raise ValueError(f"chave repetida ou sem tipo (use tipo:identificador) em {arquivo.name}: {chave}")
        itens[chave] = item
    fonte["itens"] = itens
    return fonte


def partes(chave):
    tipo, _, resto = chave.partition(":")
    return tipo, [s for s in re.split(r"[/?#&]", resto) if s]


def dinamica(chave):
    return any(DINAMICO.fullmatch(s) or RESTO.fullmatch(s) or "=[" in s for s in partes(chave)[1])


def casa(modelo, chave):
    """Dizer se uma chave concreta é uma entrada do modelo dinâmico."""
    (tm, m), (tc, c) = partes(modelo), partes(chave)
    if tm != tc or modelo == chave:
        return False
    for i, seg in enumerate(m):
        if RESTO.fullmatch(seg):
            return True
        if i >= len(c):
            return False
        nome, sep, valor = seg.partition("=")
        if sep and valor.startswith("["):
            if not c[i].startswith(nome + "="):
                return False
        elif not DINAMICO.fullmatch(seg) and seg != c[i]:
            return False
    return len(m) == len(c)


def conciliar(inv, itens, fontes, estrito):
    """Confrontar a união das descobertas com o inventário. Devolve contagens e pendências."""
    r = {"fontes": [], "problemas": [], "avisos": [], "sem_destino": [], "pendentes": [],
         "excluidas": [], "mapeadas": [], "por_modelo": [], "so_em": {}}
    proprios = set()
    for item in itens.values():
        proprios |= {item["id"], item["entrada"], item["tela"]}
    validas = []
    for f in fontes:
        pares = {(c, i["localizador"]) for c, i in f["itens"].items()}
        motivo = ""
        if not pares:
            motivo = "sem itens"
        elif {loc for _, loc in pares} <= proprios:
            motivo = "localizadores copiados do inventário"
        else:
            for outra in validas:
                if pares <= outra["pares"] or outra["pares"] <= pares:
                    motivo = "repete chaves e localizadores de " + outra["id"]
        r["fontes"].append({"id": f["id"], "tipo": f["tipo"], "itens": len(f["itens"]), "descartada": motivo})
        if motivo:
            r["problemas"].append(f"fonte {f['id']} não conta como independente: {motivo}")
        else:
            validas.append({"id": f["id"], "tipo": f["tipo"], "pares": pares})
    if len({f["id"] for f in fontes}) != len(fontes):
        raise ValueError("fontes de descoberta com id repetido")
    familias = {"estrutura" if f["tipo"] in ESTRUTURA else f["tipo"] for f in validas}
    r["familias"] = sorted(familias)
    if len(familias) < 2:
        r["problemas"].append("falta fonte independente: listagens derivadas da mesma árvore de código "
                              "contam como uma só. Cruzar com navegação observada, árvore de acessibilidade, "
                              "testes de jornada, histórias ou documentação, ou registrar a lacuna")
    elif not familias & {"navegacao", "acessibilidade"}:
        r["avisos"].append("nenhuma fonte observada em execução: estados abertos por interação podem faltar")
    uniao = {}
    for f in fontes:
        for chave, item in f["itens"].items():
            uniao.setdefault(chave, []).append((f["id"], item))
    for chave, origens in uniao.items():
        if len(origens) == 1 and len(fontes) > 1:
            r["so_em"].setdefault(origens[0][0], []).append(chave)
    mapa = {}
    for item in itens.values():
        for chave in item.get("descobertas", []):
            mapa.setdefault(chave, []).append(item["id"])
    exclusoes, globais = {}, []
    for ex in inv.get("exclusoes", []):
        chave = campo(ex, "chave")
        try:
            (texto if estrito else campo)(ex, "motivo")
            (texto if estrito else campo)(ex, "prova")
        except Incompleto as erro:
            r["problemas"].append(f"exclusão de {chave}: {erro}. Demonstrar por que não é uma superfície")
        if chave.endswith("*"):
            if not chave[:-1].partition(":")[2].strip("/"):
                raise ValueError("exclusão ampla demais: " + chave)
            globais.append(chave[:-1])
        exclusoes[chave] = ex
    pendencias = {campo(p, "chave"): campo(p, "motivo") for p in inv.get("pendencias", [])}
    for chave in sorted(uniao):
        if chave in mapa:
            r["mapeadas"].append(chave)
        elif chave in exclusoes or any(chave.startswith(g) for g in globais):
            r["excluidas"].append(chave)
        elif chave in pendencias:
            r["pendentes"].append(chave)
        elif any(casa(modelo, chave) for modelo in mapa):
            r["por_modelo"].append(chave)
        else:
            r["sem_destino"].append(chave)
    r["total"] = len(uniao)
    fora = sorted(c for c in mapa if c not in uniao)
    if fora:
        r["avisos"].append(f"{len(fora)} chave(s) mapeada(s) fora da descoberta atual (esperado só para "
                           "superfície integrada ou removida com destino): " + ", ".join(fora[:6]))
    if not estrito:
        return r
    for item in itens.values():
        nome, chaves = item["id"], item.get("descobertas", [])
        if item.get("tipo", "tela") == "tela" and not item.get("nova", False) and not chaves:
            r["problemas"].append(f"{nome}: superfície sem origem rastreável. Registrar onde foi descoberta")
        for chave in chaves:
            marcada = any(i.get("dinamica") is True for _, i in uniao.get(chave, []))
            if (dinamica(chave) or marcada) and not item.get("entradas_cobertas"):
                r["problemas"].append(f"{nome}: modelo dinâmico {chave} sem entradas_cobertas")
            pedidos = {d for _, i in uniao.get(chave, []) for d in i.get("dispositivos", []) if isinstance(d, str)}
            tem = set(item["dispositivos"]) | {e["dispositivo"] for e in item.get("inaplicaveis", [])}
            if pedidos - tem:
                r["problemas"].append(f"{nome}: descoberta em {', '.join(sorted(pedidos - tem))} sem par nem "
                                      "inaplicabilidade justificada")
    return r


def comparar_base(base, itens, linhas):
    """Detectar o que a linha de base tinha e o inventário atual deixou sem destino."""
    perdas = []
    for antigo in base["superficies"]:
        nome = antigo.get("id")
        atual = itens.get(nome)
        if atual is None:
            perdas.append(f"ID apagado desde a linha de base: {nome}")
            continue
        justificados = {e["dispositivo"] for e in atual.get("inaplicaveis", [])}
        for d in antigo.get("dispositivos", []):
            if d not in atual["dispositivos"] and d not in justificados:
                perdas.append(f"dispositivo perdido sem justificativa: {nome}/{d}")
        destinos = set(atual.get("acoes", [])) | {e["acao"] for e in atual.get("acoes_removidas", [])}
        for row in linhas:
            if row.get("id") == nome and isinstance(row.get("acoes_destino"), dict):
                destinos |= {a for a, v in row["acoes_destino"].items() if isinstance(v, str) and v.strip()}
        for acao in antigo.get("acoes", []):
            if acao not in destinos:
                perdas.append(f"ação sem destino: {nome} · {acao}")
    return perdas


def repeticoes(registros, itens):
    """Mudança idêntica em superfícies distintas é mudança compartilhada, não revisão por tela."""
    copias, merito = [], []
    grupos = {}
    for k, (row, res) in registros.items():
        if res["situacao"] in ("verificada", "previa", "incompleta") and res["decisao"] in ("redesenhada", "mantida"):
            grupos.setdefault(res["decisao"], []).append((k, row))
    for campo_, decisao in (("mudanca", "redesenhada"), ("justificativa", "mantida"),
                            ("alternativa", "mantida"), ("comparacao", "mantida")):
        vistos = {}
        for k, row in grupos.get(decisao, []):
            valor = normal(str(row.get(campo_, "")))
            if valor:
                vistos.setdefault(valor, {}).setdefault(familia(itens, k[0]), []).append(k)
        for valor, fams in vistos.items():
            if len(fams) > 1:
                pares = [k for ks in fams.values() for k in ks]
                (copias if decisao == "redesenhada" else merito).append((campo_, pares))
        chaves = sorted(vistos)
        for i, a in enumerate(chaves):
            for b in chaves[i + 1:]:
                if set(vistos[a]) != set(vistos[b]) and SequenceMatcher(None, a, b).ratio() >= 0.9:
                    merito.append((campo_ + " quase igual", [k for fs in (vistos[a], vistos[b])
                                                             for ks in fs.values() for k in ks]))
    return copias, merito


def executar(args):
    inv = ler_inventario(args.inventario)
    itens, pares = validar_inventario(inv)
    linhas = ler_lista(args.evidencias)
    for row in linhas:
        k = (campo(row, "id"), campo(row, "dispositivo"))
        if k not in pares or pares[k] is not None:
            raise ValueError("registro fora do escopo ou duplicado: " + "/".join(k))
        pares[k] = row
    estrito, modo = args.completo, args.modo
    pasta = args.evidencias.resolve().parent
    ctx = {"estrito": estrito, "capturas": Capturas(pasta), "hashes": {}, "aparelhos": {}, "notas": [],
           "revisoes": revisoes(inv, args.inventario.resolve().parent)}
    saida, registros, falhas, causas = [], {}, 0, {}

    def anotar(k, rotulo, detalhe, linha):
        saida.append(linha)
        causas.setdefault((rotulo, detalhe), []).append(k)

    for k, row in pares.items():
        nome = "/".join(k)
        if row is None:
            anotar(k, "Sem registro", "", "Sem registro: " + nome)
            registros[k] = ({}, {"situacao": "sem-registro", "decisao": None, "faltas": [], "motivo": ""})
            continue
        try:
            registros[k] = (row, avaliar(k, row, itens[k[0]], ctx))
        except (ValueError, OSError) as erro:
            anotar(k, "Corrigir", str(erro), f"Corrigir {nome} - {erro}")
            registros[k] = (row, {"situacao": "invalida", "decisao": None, "faltas": [], "motivo": str(erro)})
            falhas += 1
    merito = []
    if estrito:
        copias, merito = repeticoes(registros, itens)
        for campo_, ks in copias:
            for k in ks:
                res = registros[k][1]
                res["faltas"].append(f"{campo_} idêntica em {len(ks)} pares de superfícies distintas: mudança "
                                     "compartilhada não comprova a revisão desta tela")
                if res["situacao"] in ("verificada", "previa"):
                    res["situacao"] = "incompleta"
    conta = {}
    for k, (row, res) in registros.items():
        nome, sit = "/".join(k), res["situacao"]
        conta[sit] = conta.get(sit, 0) + 1
        if sit in ("pendente", "bloqueada", "planejada"):
            anotar(k, row["status"], res["motivo"], f"{row['status']} {nome} {res['motivo']}")
        elif sit == "vencida":
            anotar(k, "Evidência vencida", res["motivo"] + ". Inspecionar de novo e atualizar dependencias",
                   f"Evidência vencida {nome} - {res['motivo']}. Inspecionar de novo e atualizar dependencias")
        elif sit == "incompleta":
            anotar(k, "Completar", "; ".join(res["faltas"]), f"Completar {nome} - " + "; ".join(res["faltas"]))
        elif sit == "auditada" and res.get("inspecao") == "codigo":
            anotar(k, "Auditada só no código", "validação visual pendente", f"Auditada só no código {nome}: validação visual pendente")
    saida += ctx["notas"]
    completos = {k for k, (_, res) in registros.items() if res["situacao"] == "verificada"}
    aceitos = {k for k, (_, res) in registros.items() if res["situacao"] in ACEITOS[modo]}
    inteiras = sum(all((i, d) in completos for d in item["dispositivos"]) for i, item in itens.items())
    decisoes = {d: sum(1 for k in completos if registros[k][1]["decisao"] == d) for d in DECISOES}
    unidades = {u: sum(1 for i in itens.values() if i.get("tipo", "tela") == u) for u in UNIDADES}
    pendencias = []
    conc, perdas = None, []
    if args.descobertas:
        conc = conciliar(inv, itens, [ler_fonte(a) for a in args.descobertas], estrito)
        pendencias += conc["problemas"]
        if conc["sem_destino"]:
            pendencias.append(f"{len(conc['sem_destino'])} descoberta(s) sem destino")
        if conc["pendentes"]:
            pendencias.append(f"{len(conc['pendentes'])} descoberta(s) pendente(s)")
    elif estrito:
        pendencias.append("sem --descobertas: o denominador é autodeclarado e não pode ser chamado de integral")
    if args.base:
        perdas = comparar_base(ler_inventario(args.base), itens, linhas)
        pendencias += perdas
    elif estrito and modo == "implementacao":
        pendencias.append("sem --base: IDs apagados e dispositivos perdidos não podem ser detectados")
    abertas = []
    if estrito:
        for reg in inv.get("regressoes", []):
            if campo(reg, "situacao") not in ("aberta", "corrigida"):
                raise ValueError("situacao de regressão deve ser aberta ou corrigida")
            if reg["situacao"] == "aberta":
                abertas.append(campo(reg, "descricao"))
        if abertas:
            pendencias.append(f"{len(abertas)} regressão(ões) aberta(s)")
        incertezas = [campo(i, "area") + ": " + campo(i, "motivo") for i in inv.get("incertezas", [])]
        if incertezas:
            pendencias.append("incerteza de escopo: " + "; ".join(incertezas))
        faltam = len(pares) - len(aceitos)
        if faltam:
            pendencias.append(f"{faltam} par(es) fora do critério de {modo}")
        if modo == "previa" and not conta.get("previa", 0) + conta.get("verificada", 0):
            pendencias.append("nenhuma demonstração registrada")
    codigo = 2 if falhas else (1 if pendencias or len(completos) != len(pares) and not estrito else 0)
    resumo = {
        "modo": modo if estrito else "simples", "codigo": codigo, "unidades": unidades,
        "superficies": len(itens), "superficies_completas": inteiras, "pares": len(pares),
        "pares_verificados": len(completos), "pares_aceitos_no_modo": len(aceitos), "situacoes": conta,
        "decisoes": decisoes, "invalidos": falhas, "pendencias": pendencias, "perdas_desde_a_base": perdas,
        "regressoes_abertas": abertas, "conciliacao": conc, "compartilhados": ctx["revisoes"],
        "revisao_de_merito": [{"campo": c, "pares": ["/".join(k) for k in ks]} for c, ks in merito],
        "pixels_nao_comparados": sorted(ctx["capturas"].sem_pixels), "mensagens": saida,
        "retomar_em": next(("/".join(k) for k in pares if k not in (aceitos if estrito else completos)), None),
        "auditados_so_no_codigo": sum(1 for _, res in registros.values() if res.get("inspecao") == "codigo"),
    }
    if args.json:
        print(json.dumps(resumo, ensure_ascii=False, indent=2))
        return codigo
    for (rotulo, detalhe), ks in causas.items():
        print(f"{rotulo} {nomes(ks, itens)}" + (f" - {detalhe}" if detalhe else ""))
    for nota in ctx["notas"]:
        print(nota)
    if estrito or conc:
        relatar(resumo, estrito)
    print(f"Superfícies completas: {inteiras}/{len(itens)}. Pares verificados: {len(completos)}/{len(pares)}. "
          f"Prévias: {conta.get('previa', 0)}. Bloqueios: {conta.get('bloqueada', 0)}. Registros inválidos: {falhas}.")
    resta = [k for k in pares if k not in (aceitos if estrito else completos)]
    if resta:
        print(f"Retomar em {'/'.join(resta[0])} ({registros[resta[0]][1]['situacao']}); restam {len(resta)} par(es).")
    if estrito and not pendencias and not falhas:
        so_codigo = sum(1 for _, res in registros.values() if res.get("inspecao") == "codigo")
        if so_codigo:
            print(f"Validação visual pendente em {so_codigo} par(es) auditado(s) só no código.")
        print({"implementacao": "Implementação: registros consistentes com as descobertas conciliadas.",
               "previa": "Prévia: demonstrações e plano por superfície registrados. Nada conta como implementado "
                         "até a aprovação.",
               "auditoria": "Auditoria: todas as superfícies conciliadas têm registro de inspeção. Nada foi "
                            "alterado nem verificado como implementação."}[modo])
    print(("" if conc else "O resultado cobre apenas o inventário declarado. ")
          + "Registros consistentes não medem qualidade nem provam que os testes descritos foram executados.")
    return codigo


def nomes(ks, itens, limite=8):
    """Juntar pares do mesmo motivo: a superfície inteira vira só o ID."""
    por_id = {}
    for i, d in ks:
        por_id.setdefault(i, []).append(d)
    partes = [i if len(ds) > 1 and len(ds) == len(itens[i]["dispositivos"]) else ", ".join(f"{i}/{d}" for d in ds)
              for i, ds in por_id.items()]
    return ", ".join(partes[:limite]) + (f" e mais {len(partes) - limite}" if len(partes) > limite else "")


def relatar(r, estrito):
    c, s, d = r["conciliacao"], r["situacoes"], r["decisoes"]
    if estrito:
        print(f"Modo: {r['modo']} integral.")
    if c:
        nomes = ", ".join(f"{f['id']} ({f['tipo']}, {f['itens']} itens)" for f in c["fontes"])
        print(f"Fontes de descoberta: {nomes}.")
        print(f"Descobertas na união: {c['total']}. Mapeadas: {len(c['mapeadas'])}. Cobertas por modelo dinâmico: "
              f"{len(c['por_modelo'])}. Excluídas com razão: {len(c['excluidas'])}. Pendentes: {len(c['pendentes'])}. "
              f"Sem destino: {len(c['sem_destino'])}.")
        for fonte, chaves in sorted(c["so_em"].items()):
            print(f"  Só em {fonte}: " + ", ".join(sorted(chaves)[:6]) + (f" e mais {len(chaves) - 6}" if len(chaves) > 6 else ""))
        for chave in c["sem_destino"][:20]:
            print("  Sem destino: " + chave)
        for aviso in c["avisos"]:
            print("  Aviso: " + aviso)
    u = r["unidades"]
    print(f"Inventário: {u['tela']} tela(s), {u['variante']} variante(s), {u['jornada']} jornada(s); "
          f"{r['pares']} par(es) com dispositivo.")
    contas = [("alterados", d["redesenhada"]), ("integrados", d["integrada"]), ("criados", d["nova"]), ("mantidos", d["mantida"]),
              ("auditados", s.get("auditada", 0)), ("em prévia", s.get("previa", 0)), ("planejados", s.get("planejada", 0)),
              ("bloqueados", s.get("bloqueada", 0)), ("pendentes", s.get("pendente", 0) + s.get("sem-registro", 0)),
              ("incompletos", s.get("incompleta", 0)), ("vencidos", s.get("vencida", 0))]
    print("Revisão por par: " + ", ".join(f"{n} {v}" for n, v in contas if v) + ".")
    for item in r["revisao_de_merito"]:
        print(f"  Revisar mérito ({item['campo']} repetida): " + ", ".join(item["pares"]))
    if r["pixels_nao_comparados"]:
        print("  Pixels não comparados, conferir visualmente: " + ", ".join(r["pixels_nao_comparados"]))
    for p in r["pendencias"]:
        print("  Pendência: " + p)


def main():
    for fluxo in (sys.stdout, sys.stderr):
        fluxo.reconfigure(encoding="utf-8", errors="replace")
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("inventario", type=Path)
    parser.add_argument("evidencias", type=Path)
    parser.add_argument("--completo", action="store_true",
                        help="modo integral: exige descobertas independentes conciliadas e decisão por superfície")
    parser.add_argument("--descobertas", nargs="+", type=Path, default=[], metavar="JSON",
                        help="arquivos de descobertas, um por fonte (ver descobrir.py)")
    parser.add_argument("--base", type=Path, help="primeira versão do inventário, para detectar perdas")
    parser.add_argument("--modo", choices=MODOS, default="implementacao",
                        help="critério de entrega do modo integral (padrão: implementacao)")
    parser.add_argument("--json", action="store_true", help="imprimir o relatório em JSON")
    args = parser.parse_args()
    try:
        return executar(args)
    except (OSError, ValueError) as erro:
        print("Erro:", erro, file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
