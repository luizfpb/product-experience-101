"""Listar superfícies candidatas para confrontar com o inventário.

  python descobrir.py codigo PASTA [PASTA ...] [--saida ARQ.json]
      Varre o código e lista páginas HTML, rotas por pasta (Next.js, SvelteKit,
      Expo Router), rotas e telas declaradas, diálogos, abas, saídas, permissões,
      flags e atalhos. É uma lista de candidatas: nem piso nem teto.
  python descobrir.py manual NOTAS.txt --tipo navegacao --fonte ID [--saida ARQ.json]
      Converte anotações de qualquer plataforma. Uma linha por achado:
      chave | localizador | rótulo opcional | dispositivos opcionais
  python descobrir.py rascunho DESC.json [...] [--inventario INV.json] [--saida ARQ.json]
      [--dispositivos celular,tablet,desktop] [--perfil TEXTO] [--evidencias EV.json]
      Gera linhas de inventário para as descobertas ainda sem destino, com entrada,
      estado e dispositivos preenchidos. Fica por conta de quem revisa dizer a tarefa
      de cada tela. --evidencias cria as linhas pendentes de cada par, que passam a
      ser o registro de onde o trabalho parou.

Saída 0 com itens, 1 sem nenhum item, 2 para entrada inválida.
"""
import argparse
import json
from pathlib import Path
import re
import sys

IGNORAR = {"vendor", "node_modules", "coverage", "build", "dist", "out", "target", "__pycache__",
           "generated", "storybook-static", "test", "tests", "__tests__"}
CODIGO = {".js", ".jsx", ".ts", ".tsx", ".mjs", ".vue", ".svelte", ".astro", ".dart", ".kt", ".swift", ".xml"}
PAGINA = {".js", ".jsx", ".ts", ".tsx", ".mdx"}
ESTADOS = {"loading": "carregando", "error": "erro", "not-found": "nao-encontrado", "global-error": "erro-global",
           "404": "nao-encontrado", "500": "erro", "_error": "erro", "+error": "erro", "+not-found": "nao-encontrado"}
INTERCEPTA = re.compile(r"^(\(\.{1,3}\))+(.+)$")
GERAIS = {
    "dialogo": r"<dialog\b|role=[\"'](?:alert)?dialog|<(?:Alert)?(?:Dialog|Modal|Drawer|Sheet|BottomSheet)\b"
               r"|\bshow(?:Dialog|ModalBottomSheet)\(|\.(?:sheet|alert|confirmationDialog)\(",
    "aba": r"role=[\"']tab[\"']|<(?:Tabs|TabList|TabsList|TabBar|TabView)\b",
    "saida": r"window\.print\(|\bdownload(?:=|\s*>|\s+\w)|text/csv|application/pdf|Content-Disposition|@media\s+print",
    "permissao": r"\b(?:hasPermission|hasRole|canAccess|requireRole|requirePermission|isAdmin|checkSelfPermission)\b"
                 r"|<Can\b|\.Protected\b|\bForbidden\b|data-requer",
    "flag": r"\b(?:featureFlag|isFeatureEnabled|useFeatureFlag|useFlag)\b|\bFEATURE_[A-Z_]+",
    "atalho": r"accesskey=|aria-keyshortcuts=|\buseHotkeys\(|Mousetrap\.bind|registerShortcut"
              r"|addEventListener\(\s*[\"']keydown",
}
DECLARADAS = [
    ("rota", r"<Route\b[^>]*?\bpath=[\"']([^\"']+)"),
    ("rota", r"\b(?:route|GoRoute)\(\s*(?:path:\s*)?[\"']([^\"']+)[\"']"),
    ("tela", r"<\w+\.Screen\b[^>]*?\bname=[\"']([^\"']+)"),
    ("tela", r"\bcomposable\(\s*(?:route\s*=\s*)?\"([^\"]+)\""),
    ("tela", r"\b(?:composable|entry)<(\w+)>"),
    ("dialogo", r"\bdialog<(\w+)[,>]"),
    ("tela", r"<(?:fragment|activity)\b[^>]*?android:id=\"@\+id/([^\"]+)\""),
    ("dialogo", r"<dialog\b[^>]*?android:id=\"@\+id/([^\"]+)\""),
]
OBJETO_ROTA = re.compile(r"\bpath:\s*[\"']([^\"']*)[\"']")
LIGACAO = re.compile(r"(?:href|to)\s*[=:]\s*\{?\s*[\"'`]([^\"'`#?\s]+)|(?:navigate|push|replace|goto)\(\s*[\"'`]([^\"'`#?\s]+)")
LIMITES = ("Lista de candidatas obtida do código. Não vê diálogos e abas abertos por estado, rotas montadas em "
           "tempo de execução, redirecionamentos, papéis, flags remotas nem saídas geradas no servidor. "
           "Rotas por convenção de pasta são exatas; o restante é heurístico.")


RAIZES_DE_ROTA = {"app", "pages", "routes"}


def sem_comentarios(texto):
    """Apagar comentários preservando as quebras de linha, para manter a numeração."""
    def vazio(m):
        return re.sub(r"[^\n]", " ", m.group(0))
    texto = re.sub(r"/\*.*?\*/|<!--.*?-->", vazio, texto, flags=re.S)
    return re.sub(r"(?m)(?<![:\"'`\w])//[^\n]*", vazio, texto)


def arquivos(raiz, ignorados):
    for p in sorted(raiz.iterdir()):
        if p.is_symlink():
            ignorados["link simbólico"] = ignorados.get("link simbólico", 0) + 1
        elif p.name.startswith(".") or p.name in IGNORAR:
            continue
        elif p.is_dir():
            yield from arquivos(p, ignorados)
        elif p.is_file():
            if p.stat().st_size > 2097152:
                ignorados["maior que 2 MiB"] = ignorados.get("maior que 2 MiB", 0) + 1
            else:
                yield p


def rota_de_pastas(segmentos):
    """Normalizar pastas em rota. Devolve (rota, variante) ou None para pasta privada."""
    saida, variante = [], ""
    for s in segmentos:
        m = INTERCEPTA.match(s)
        if s.startswith("_"):
            return None
        if m:
            variante = "interceptada"
            saida.append(m.group(2))
        elif s.startswith("(") and s.endswith(")"):
            continue
        elif s.startswith("@"):
            variante = variante or "slot " + s[1:]
        else:
            saida.append(s)
    return "/" + "/".join(saida), variante


def por_convencao(rel):
    """Reconhecer um arquivo de rota por convenção de pasta. Devolve (tipo, chave, variante) ou None."""
    partes, nome, ext = list(rel.parts[:-1]), rel.stem, rel.suffix.lower()
    if "routes" in partes and nome.startswith("+"):
        base = rota_de_pastas(partes[partes.index("routes") + 1:])
        if base is None:
            return None
        if nome.split("@")[0] == "+page" and ext == ".svelte":
            return "rota", base[0], base[1]
        if nome.split(".")[0] == "+server":
            return "manipulador", base[0], ""
        return ("estado", base[0] + "#erro", "") if nome == "+error" else None
    if ext not in PAGINA:
        return None
    if "app" in partes:
        base = rota_de_pastas(partes[partes.index("app") + 1:])
        if base is None:
            return None
        caminho, variante = base
        if nome == "page":
            return "rota", caminho, variante
        if nome == "route":
            return "manipulador", caminho, ""
        if nome in ESTADOS:
            return "estado", caminho + "#" + ESTADOS[nome], variante
        if nome.endswith("+api"):
            return "manipulador", (caminho.rstrip("/") + "/" + nome[:-4]), ""
        if nome in ("layout", "template", "default", "_layout") or nome.startswith(("+", "_")):
            return None
        return ("expo", (caminho.rstrip("/") + ("" if nome == "index" else "/" + nome)) or "/", variante)
    if "pages" in partes:
        resto = partes[partes.index("pages") + 1:]
        if nome in ESTADOS:
            return "estado", "/#" + ESTADOS[nome], ""
        if nome.startswith("_"):
            return None
        caminho = "/" + "/".join(resto + ([] if nome == "index" else [nome]))
        return ("manipulador" if resto[:1] == ["api"] else "rota"), caminho, ""
    return None


def coletar(raizes):
    itens, ligacoes, ignorados, lidos, parametros = {}, set(), {}, 0, {}

    def anotar(tipo, ident, onde, precisao, **extras):
        chave = f"{tipo}:{ident}"
        if chave in itens:
            itens[chave]["ocorrencias"] = itens[chave].get("ocorrencias", 1) + 1
            return
        itens[chave] = {"chave": chave, "tipo": tipo, "localizador": onde, "precisao": precisao,
                        **{k: v for k, v in extras.items() if v}}

    for raiz in raizes:
        raiz = raiz.resolve()
        lista = [raiz] if raiz.is_file() else list(arquivos(raiz, ignorados))
        base = raiz.parent if raiz.is_file() else raiz
        expo = any(p.stem == "_layout" for p in lista)
        for p in lista:
            rel = p.relative_to(base)
            ext, onde = p.suffix.lower(), rel.as_posix()
            if ext not in CODIGO | PAGINA | {".html", ".htm"}:
                continue
            bruto = p.read_text(encoding="utf-8-sig", errors="replace")
            if re.search(r"@generated|DO NOT EDIT|Code generated by", bruto[:400]) or ".min." in p.name:
                ignorados["gerado ou minificado"] = ignorados.get("gerado ou minificado", 0) + 1
                continue
            lidos += 1
            texto = sem_comentarios(bruto)

            def linha(m):
                return f"{onde}:{texto.count(chr(10), 0, m.start()) + 1}"

            for m in LIGACAO.finditer(texto):
                ligacoes.add((onde, (m.group(1) or m.group(2)).split("?")[0]))
            if ext in (".html", ".htm"):
                pagina = "/" + onde
                titulo = re.search(r"<title>([^<]+)|<h1[^>]*>([^<]+)", texto, re.I)
                anotar("pagina", pagina, onde, "convencao",
                       rotulo=(titulo.group(1) or titulo.group(2)).strip() if titulo else "")
                for n, m in enumerate(re.finditer(r"<dialog\b([^>]*)>|<\w+\b([^>]*role=[\"'](?:alert)?dialog[^>]*)>", texto, re.I), 1):
                    ident = re.search(r"\bid=[\"']([^\"']+)", m.group(1) or m.group(2) or "")
                    anotar("dialogo", f"{pagina}#{ident.group(1) if ident else n}", linha(m), "convencao")
                for n, m in enumerate(re.finditer(r"<\w+\b([^>]*role=[\"']tab[\"'][^>]*)>", texto, re.I), 1):
                    ident = re.search(r"\b(?:aria-controls|id)=[\"']([^\"']+)", m.group(1))
                    anotar("aba", f"{pagina}#{ident.group(1) if ident else n}", linha(m), "convencao")
                for m in re.finditer(r"<a\b[^>]*\bdownload\b[^>]*>", texto, re.I):
                    alvo = re.search(r"\bhref=[\"']([^\"']+)", m.group(0))
                    anotar("saida", f"{pagina}#baixar-{alvo.group(1) if alvo else 'arquivo'}", linha(m), "convencao")
                m = re.search(r"window\.print\(", texto)
                if m:
                    anotar("saida", pagina + "#imprimir", linha(m), "convencao")
                for m in re.finditer(r"\baccesskey=[\"']([^\"']+)", texto, re.I):
                    anotar("atalho", f"{pagina}#{m.group(1)}", linha(m), "convencao")
                for m in re.finditer(r"\bhref=[\"']([^\"'#:]+\.html?)\?([^\"'#]+)", texto, re.I):
                    alvo = "pagina:/" + (rel.parent / m.group(1)).as_posix().lstrip("./")
                    parametros.setdefault(alvo, set()).update(par.split("=")[0] for par in m.group(2).split("&"))
                continue
            achado = por_convencao(Path(raiz.name) / rel if raiz.name in RAIZES_DE_ROTA and raiz.is_dir() else rel)
            if achado and (achado[0] != "expo" or expo):
                tipo, caminho, variante = achado
                tipo = "rota" if tipo == "expo" else tipo
                anotar(tipo, caminho + ("~" + variante.replace(" ", "-") if variante else ""), onde, "convencao",
                       variante=variante, dinamica=bool(re.search(r"\[|\$", caminho)))
            for tipo, padrao in DECLARADAS:
                for m in re.finditer(padrao, texto):
                    anotar(tipo, m.group(1), linha(m), "heuristica", dinamica=bool(re.search(r"[:*\[{$]", m.group(1))))
            if re.search(r"createBrowserRouter|createRoutesFromElements|RouteObject|\broutes\s*[:=]", texto):
                for m in OBJETO_ROTA.finditer(texto):
                    anotar("rota", "/" + m.group(1).lstrip("/"), linha(m), "heuristica",
                           dinamica=bool(re.search(r"[:*]", m.group(1))))
            for tipo, padrao in GERAIS.items():
                achados = list(re.finditer(padrao, texto))
                if achados:
                    anotar(tipo, onde, linha(achados[0]), "heuristica", ocorrencias=len(achados))
    for chave, nomes in parametros.items():
        if chave in itens:
            itens[chave].update(dinamica=True, parametros=sorted(nomes))
    alvos = {}
    for origem, alvo in ligacoes:
        alvos.setdefault(alvo.lstrip("./").strip("/"), set()).add(origem)
    for item in itens.values():
        if item["tipo"] in ("rota", "pagina") and not item.get("dinamica") and "~" not in item["chave"]:
            caminho = item["chave"].split(":", 1)[1].strip("/")
            de_fora = {o for nome in (caminho, caminho.rsplit("/", 1)[-1]) for o in alvos.get(nome, ())}
            if caminho and not de_fora - {item["localizador"].split(":")[0]}:
                item["sem_ligacao_de_entrada"] = True
    return [itens[k] for k in sorted(itens)], ignorados, lidos


def cmd_codigo(args):
    for raiz in args.pastas:
        if not raiz.exists() or raiz.is_symlink():
            raise ValueError("use uma pasta ou arquivo existente: " + raiz.name)
    itens, ignorados, lidos = coletar(args.pastas)
    resumo = {}
    for item in itens:
        resumo[item["tipo"]] = resumo.get(item["tipo"], 0) + 1
    return {"formato": "descobertas/1",
            "fonte": {"id": args.fonte, "tipo": "codigo", "metodo": "descobrir.py codigo", "limites": LIMITES},
            "resumo": {"arquivos_lidos": lidos, "por_tipo": resumo, "ignorados": ignorados}, "itens": itens}


def cmd_manual(args):
    itens, vistas = [], set()
    for n, bruta in enumerate(args.notas.read_text(encoding="utf-8-sig").splitlines(), 1):
        if not bruta.strip() or bruta.lstrip().startswith("#"):
            continue
        col = [c.strip() for c in bruta.split("|")]
        chave = ("rota:" + col[0]) if col[0].startswith("/") else col[0]
        if ":" not in chave or len(col) < 2 or not col[1] or chave in vistas:
            raise ValueError(f"linha {n}: use 'tipo:identificador | localizador' sem repetir chaves")
        vistas.add(chave)
        item = {"chave": chave, "tipo": chave.split(":")[0], "localizador": col[1]}
        if len(col) > 2 and col[2]:
            item["rotulo"] = col[2]
        if len(col) > 3 and col[3]:
            item["dispositivos"] = [d.strip() for d in col[3].split(",") if d.strip()]
        if re.search(r"\[[^\]]+\]|/:\w", chave):
            item["dinamica"] = True
        itens.append(item)
    return {"formato": "descobertas/1",
            "fonte": {"id": args.fonte, "tipo": args.tipo, "metodo": args.metodo or f"anotação manual em {args.notas.name}",
                      "limites": args.limites or "Só registra o que foi visitado ou lido por quem anotou."},
            "itens": sorted(itens, key=lambda i: i["chave"])}


def cmd_rascunho(args):
    inv = {"superficies": []}
    if args.inventario:
        lido = json.loads(args.inventario.read_text(encoding="utf-8-sig"))
        inv = {"superficies": lido} if isinstance(lido, list) else lido
    feitas = {c for s in inv["superficies"] for c in s.get("descobertas", [])}
    feitas |= {e.get("chave") for k in ("exclusoes", "pendencias") for e in inv.get(k, [])}
    ids = {s.get("id") for s in inv["superficies"]}
    aparelhos = [d.strip() for d in args.dispositivos.split(",") if d.strip()]
    if not aparelhos or len(aparelhos) != len(set(aparelhos)):
        raise ValueError("--dispositivos precisa de nomes distintos separados por vírgula")
    novas = {}
    for arq in args.descobertas:
        dados = json.loads(arq.read_text(encoding="utf-8-sig"))
        if not isinstance(dados, dict) or not isinstance(dados.get("itens"), list):
            raise ValueError(arq.name + " não é um arquivo de descobertas")
        for item in dados["itens"]:
            novas.setdefault(item["chave"], item)
    for chave in sorted(set(novas) - feitas):
        item = novas[chave]
        if item.get("tipo") in ("rota", "pagina", "tela"):
            base = re.sub(r"[^a-z0-9]+", ".", chave.split(":", 1)[1].lower()).strip(".") or "raiz"
            ident, n = base, 2
            while ident in ids:
                ident, n = f"{base}.{n}", n + 1
            ids.add(ident)
            local = chave.split(":", 1)[1]
            linha = {"id": ident, "tipo": "tela", "tela": item.get("rotulo") or local, "entrada": item.get("localizador") or local,
                     "perfil": args.perfil or "...", "estado": "padrão", "tarefa": "...",
                     "dispositivos": item.get("dispositivos") or aparelhos, "nova": False, "descobertas": [chave]}
            if item.get("dinamica"):
                linha["entradas_cobertas"] = []
            inv["superficies"].append(linha)
        else:
            inv.setdefault("pendencias", []).append(
                {"chave": chave, "motivo": "...", "onde": item.get("localizador", "")})
    if args.evidencias:
        linhas = json.loads(args.evidencias.read_text(encoding="utf-8-sig")) if args.evidencias.is_file() else []
        if not isinstance(linhas, list):
            raise ValueError(args.evidencias.name + " não é uma lista de evidências")
        feitos = {(e.get("id"), e.get("dispositivo")) for e in linhas if isinstance(e, dict)}
        linhas += [{"id": s["id"], "dispositivo": d, "status": "pendente", "motivo": "Ainda não inspecionada"}
                   for s in inv["superficies"] for d in s.get("dispositivos", []) if (s.get("id"), d) not in feitos]
        args.evidencias.write_text(json.dumps(linhas, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n")
    return inv


def main():
    for fluxo in (sys.stdout, sys.stderr):
        fluxo.reconfigure(encoding="utf-8", errors="replace")
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="comando", required=True)
    c = sub.add_parser("codigo", help="listar candidatas a partir do código")
    c.add_argument("pastas", nargs="+", type=Path)
    c.add_argument("--fonte", default="codigo", help="identificador da fonte (padrão: codigo)")
    m = sub.add_parser("manual", help="converter anotações em descobertas")
    m.add_argument("notas", type=Path)
    m.add_argument("--tipo", required=True,
                   help="navegacao, acessibilidade, testes, historias, documentacao, build ou outro")
    m.add_argument("--fonte", required=True, help="identificador da fonte")
    m.add_argument("--metodo", help="como a lista foi obtida")
    m.add_argument("--limites", help="o que esta fonte não enxerga")
    r = sub.add_parser("rascunho", help="gerar linhas de inventário para descobertas sem destino")
    r.add_argument("descobertas", nargs="+", type=Path)
    r.add_argument("--inventario", type=Path, help="inventário existente a completar")
    r.add_argument("--dispositivos", default="celular,tablet,desktop", help="aparelhos das telas novas (padrão: os três)")
    r.add_argument("--perfil", help="quem usa as telas novas, quando é um só")
    r.add_argument("--evidencias", type=Path, help="criar neste arquivo as linhas pendentes que faltam")
    for p in (c, m, r):
        p.add_argument("--saida", type=Path, help="gravar em arquivo em vez de imprimir")
    args = ap.parse_args()
    try:
        dados = {"codigo": cmd_codigo, "manual": cmd_manual, "rascunho": cmd_rascunho}[args.comando](args)
    except (OSError, ValueError, KeyError) as erro:
        print("Erro:", erro, file=sys.stderr)
        return 2
    texto = json.dumps(dados, ensure_ascii=False, indent=2) + "\n"
    if args.saida:
        args.saida.write_text(texto, encoding="utf-8", newline="\n")
        print(f"Gravado: {args.saida.name}")
    else:
        sys.stdout.write(texto)
    if args.comando == "rascunho":
        return 0
    return 0 if dados["itens"] else 1


if __name__ == "__main__":
    sys.exit(main())
