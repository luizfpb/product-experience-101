"""Localizar indícios para revisão de UI. Não classificar autoria, gosto ou qualidade.

Uso:
  python sinais.py PASTA_OU_ARQUIVO [...] [--detalhe] [--json]

Lê o código-fonte e agrupa os achados por causa. A saída padrão é compacta: uma
linha por arquivo, só com o que pede revisão. --detalhe acrescenta motivo,
alternativa, exceção e todas as ocorrências. É análise estática: não vê estilos computados,
temas, estados nem área visível. Cada achado é um indício a confirmar na tela
renderizada, nunca um defeito confirmado. Saída 0 quando leu arquivos, 1 quando
não havia arquivo elegível, 2 para erro de uso.
"""
from pathlib import Path
import argparse
import colorsys
import json
import re
import sys

EXTS = {".css", ".scss", ".sass", ".less", ".tsx", ".jsx", ".ts", ".js", ".mjs", ".vue",
        ".html", ".svelte", ".astro", ".svg", ".xaml", ".qml", ".xml", ".razor", ".hbs", ".cshtml", ".dart", ".kt", ".swift"}
FOLHAS = {".css", ".scss", ".sass", ".less"}
IGNORAR = {"vendor", "node_modules", "coverage", "build", "dist", "out", "target",
           "__pycache__", "generated", "storybook-static"}
REGRAS = {
    "trama": (r"(?<![a-z0-9])(?:(?:bg|background|hero|surface|pattern|mask)[-_]?(?:grid|dots?|dotted|mesh|blueprint)"
              r"|(?:grid|dots?|dotted|mesh|blueprint)[-_]?(?:bg|background|pattern|overlay))(?![a-z0-9])"),
    "camadas": r"<pattern(?=[\s/>])|(?:repeating-)?(?:linear|radial|conic)-gradient|bg-(?:gradient|linear|radial|conic)-|feGaussianBlur|backdrop-filter|backdrop-blur|text-transparent\b",
    "estilo-tipografico": r"\b(?:Inter|Geist|Manrope|Poppins|Space Grotesk|Space_Grotesk)\b|tracking-(?:widest|wider)|letter-spacing\s*:\s*(?:0?\.[12]\d*em|[2-9]px)",
    "paleta": r"\b(?:from|to|via|bg|text)-(?:violet|purple|cyan|indigo|fuchsia|lime)-\d|#(?:6366f1|8b5cf6|a855f7|06b6d4|00ffff|a3e635)\b",
    "cartoes-e-capsulas": r"<(?:Card|Badge|Pill|StatCard|MetricCard)\b|rounded-(?:full|[23]xl)|border-radius\s*:\s*(?:999|50%)",
    "texto-generico": r"desbloqueie (?:o |seu )?potencial|eleve (?:sua|seu)|próximo nível|revolucione|experiência única|insights poderosos|potencializado por ia|tudo em um só lugar|unlock your potential|elevate your|next level|powered by ai"
}
PADROES = [(k, re.compile(v, re.I)) for k, v in REGRAS.items()]
ROTULO_COM_SIMBOLO = re.compile(
    r"<(h[1-6]|button|a)(?:\s[^<>]*)?>\s*"
    r"(?:([🚀💡⭐🌟✨⚡🧠🏆🎯]\ufe0f?)|<(Sparkles(?:Icon)?)(?:\s[^<>]*)?/>)"
    r"\s*([^\W\d_][^<>{}]*)</\1\s*>", re.I)
GUIA = {
    "faixa": ("veto editorial",
              "Faixa colorida na borda de um bloco costuma enfeitar sem informar e entrega a hierarquia à cor.",
              "Refazer a hierarquia com alinhamento, contraste tipográfico, proximidade e conteúdo. Não migrar a faixa para outra borda.",
              "Indica foco, cursor, seleção, série, eixo, citação, linha do tempo ou erro, com pista além da cor."),
    "cor-em-muitos-papeis": ("indício contextual",
                             "A mesma cor aparece em papéis de natureza diferente. Quando o destaque marca tudo, deixa de dizer o que é ação.",
                             "Listar os papéis, reservar a cor para os que precisam dela e resolver os demais com peso, tamanho, posição ou neutros.",
                             "A identidade aprovada pede presença forte e os papéis continuam distinguíveis sem cor."),
    "foco-removido": ("defeito funcional provável",
                      "O contorno de foco foi removido sem substituto na mesma regra (WCAG 2.2, 2.4.7).",
                      "Manter um indicador de foco visível no componente responsável.",
                      "Outra regra do mesmo componente define o indicador. Confirmar com o teclado."),
    "altura-de-tela": ("indício contextual",
                       "100vh ignora as barras do navegador do celular e pode cortar o fim da tela.",
                       "Usar unidades dinâmicas (dvh, svh) ou deixar a altura vir do conteúdo.",
                       "A área é só de computador ou o projeto já define a alternativa em outro arquivo."),
    "largura-fixa": ("indício contextual",
                     "Largura fixa em pixels não acompanha telas menores, janelas redimensionadas nem zoom.",
                     "Dimensionar pelo conteúdo e pelo espaço: min(), clamp(), frações de grade, max-width.",
                     "O elemento rola dentro de um contêiner próprio ou a medida é de mídia impressa."),
    "zoom-bloqueado": ("defeito funcional provável",
                       "A marcação impede ampliar a página (WCAG 2.2, 1.4.4).",
                       "Remover user-scalable=no e maximum-scale=1.", "Não há exceção comum em aplicativos."),
    "movimento-sem-reducao": ("defeito funcional provável",
                              "Há animações ou transições e nenhuma consulta a prefers-reduced-motion nos arquivos lidos.",
                              "Oferecer um ramo com movimento reduzido para o que desloca ou pisca.",
                              "O ramo existe em arquivo não lido ou é aplicado pela plataforma."),
    "fonte-sem-fallback": ("defeito funcional provável",
                           "A pilha de fontes não termina em família genérica. Se a fonte não carregar, o resultado é imprevisível.",
                           "Declarar um fallback de métricas próximas e uma família genérica.",
                           "A fonte é do sistema e existe em todas as plataformas atendidas."),
    "trama": ("veto editorial", "O nome sugere grade, pontilhado ou malha técnica de fundo.",
              "Se a trama for decorativa, remover na origem.",
              "É linha de referência de gráfico, grade de editor, régua ou tabela."),
    "camadas": ("indício contextual", "Um padrão SVG, degradê ou desfoque pode ter usos distintos.",
                "Comparar com e sem a camada. Remover grades, pontilhados genéricos e halos usados como enfeite.",
                "A camada distingue dados ou superfícies, ou melhora o acabamento sem prejudicar o uso."),
    "simbolos-em-rotulos": ("indício contextual", "Rótulos distintos começam com emojis ou ícones de brilho.",
                            "Conferir se cada símbolo ajuda a reconhecer a ação. Experimentar só o texto.",
                            "O símbolo tem sentido preciso ou combina com o público, o conteúdo ou a interação social."),
    "estilo-tipografico": ("lembrete", "Fonte ou espaçamento muito recorrente. A declaração não diz se a composição funciona.",
                           "Comparar duas composições com o conteúdo real e conferir a fonte efetivamente carregada.",
                           "A família atende à tarefa: algarismos tabulares, distinção de 0/O e Il1, acentos e largura."),
    "paleta": ("lembrete", "Matiz recorrente. O nome da cor não é o problema.",
               "Auditar os papéis que a cor exerce em vez de trocá-la por outro matiz.", "A cor vem da identidade aprovada."),
    "cartoes-e-capsulas": ("indício contextual", "Cartões e cápsulas repetidos podem substituir hierarquia por moldura.",
                           "Agrupar por alinhamento e ritmo. Reservar a cápsula para o que é estado ou filtro.",
                           "O contêiner delimita um objeto manipulável."),
    "texto-generico": ("veto editorial", "Texto publicitário em área operacional.",
                       "Descrever o fato e a ação possível com o vocabulário do produto.", "É material de divulgação fora da tarefa."),
}
FUNCIONAL = re.compile(r"focus|select|aria-|active|current|checked|quote|cite|timeline|step|error|invalid|danger|cursor|caret|axis|series|diff|\btab|resize|progress|separator|divider|handle|splitter|chart|editor|canvas|ruler|grid-lines|plot", re.I)
DECORATIVO = re.compile(r"card|panel|metric|stat|kpi|callout|box|block|item|tile|widget|banner|section|note|feature|hero|\bbody\b|page|app\b", re.I)
PAPEIS = [
    ("foco", "interativo", r":focus|outline"),
    ("seleção", "interativo", r"aria-selected|aria-current|selected|\.active|is-active|checked|current"),
    ("feedback", "feedback", r"error|danger|invalid|success|warning|toast"),
    ("ação", "interativo", r"button|btn|submit|cta|type="),
    ("navegação", "interativo", r"\bnav\b|menu|sidebar|\btab|breadcrumb"),
    ("link", "interativo", r"(?:^|[\s>+~])a(?:$|[:.\[\s])|\blink"),
    ("título", "conteúdo", r"\bh[1-6]\b|title|heading|headline"),
    ("valor", "conteúdo", r"value|metric|kpi|stat|number|amount|total|price"),
    ("etiqueta", "conteúdo", r"\btag\b|badge|chip|pill|label"),
    ("marca", "marca", r"logo|brand"),
    ("ícone", "conteúdo", r"icon|glyph|svg"),
    ("metadado", "conteúdo", r"meta|caption|hint|muted|eyebrow|kicker|subtitle"),
    ("dados", "dados", r"chart|series|\bbar\b|axis|legend|plot"),
]
PINTURA = re.compile(r"^(?:color|background(?:-color)?|border(?:-[a-z-]+)?|outline(?:-color)?|box-shadow|fill|stroke|text-decoration(?:-color)?|accent-color|caret-color)$")
MATIZES = "red|orange|amber|yellow|lime|green|emerald|teal|cyan|sky|blue|indigo|violet|purple|fuchsia|pink|rose|primary|brand|accent|secondary"
UTIL_COR = re.compile(r"(?<![\w-])((?:[\w\[\]=-]+:)*)(text|bg|border|ring|fill|stroke|from|via|to|decoration|outline|divide|accent|caret)-(" + MATIZES + r")(?:-\d{2,3})?(?:/\d+)?(?![\w-])")
UTIL_FAIXA = re.compile(r"(?<![\w-])((?:[\w\[\]=-]+:)*)border-([lrset])-(?:[248]|\[[^\]]+\])(?![\w-])")
MEDIDA = re.compile(r"(-?\d*\.?\d+)(px|rem|em)?")


def sem_comentarios(texto):
    def vazio(m):
        return re.sub(r"[^\n]", " ", m.group(0))
    texto = re.sub(r"/\*.*?\*/|<!--.*?-->", vazio, texto, flags=re.S)
    return re.sub(r"(?m)(?<![:\"'`\w])//[^\n]*", vazio, texto)


def listar(raiz, ignorados):
    if raiz.is_file():
        yield raiz
        return
    for p in sorted(raiz.iterdir()):
        if p.is_symlink():
            ignorados["link simbólico"] = ignorados.get("link simbólico", 0) + 1
        elif p.name.startswith(".") or p.name in IGNORAR:
            continue
        elif p.is_dir():
            yield from listar(p, ignorados)
        elif p.is_file():
            yield p


def px(valor):
    """Converter a primeira medida em px aproximados. None quando não há medida fixa."""
    if re.search(r"\bthick\b", valor):
        return 5.0
    m = MEDIDA.search(valor)
    if not m or not m.group(1) or (m.group(2) is None and float(m.group(1)) != 0):
        return None
    return float(m.group(1)) * (16 if m.group(2) in ("rem", "em") else 1)


def cor(valor):
    """Devolver (matiz, saturação, luminosidade) de uma cor literal, ou None."""
    m = re.search(r"#([0-9a-f]{3,8})\b", valor, re.I)
    if m and len(m.group(1)) in (3, 4, 6, 8):
        h = m.group(1)
        if len(h) < 6:
            h = "".join(c * 2 for c in h)
        r, g, b = (int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))
    else:
        m = re.search(r"rgba?\(\s*(\d+)[\s,]+(\d+)[\s,]+(\d+)", valor, re.I)
        if m:
            r, g, b = (min(int(v), 255) / 255 for v in m.groups())
        else:
            m = re.search(r"hsla?\(\s*(-?[\d.]+)(?:deg)?[\s,]+([\d.]+)%[\s,]+([\d.]+)%", valor, re.I)
            if not m:
                return None
            return float(m.group(1)) % 360, float(m.group(2)) / 100, float(m.group(3)) / 100
    h, l, s = colorsys.rgb_to_hls(r, g, b)
    return h * 360, s, l


def cromatica(c):
    return c is not None and c[1] >= 0.25 and 0.12 < c[2] < 0.93


def classe(contexto):
    if FUNCIONAL.search(contexto):
        return "funcional provável"
    return "decorativo provável" if DECORATIVO.search(contexto) else "indeterminado"


def papel(seletor, prop=""):
    alvo = seletor + " " + (prop if prop.startswith("outline") else "")
    for nome, grupo, padrao in PAPEIS:
        if re.search(padrao, alvo, re.I):
            return nome, grupo
    if prop.startswith("border") or prop == "box-shadow":
        return "borda ou sombra", "decoração"
    if prop.startswith("background"):
        return "fundo", "decoração"
    return "texto", "conteúdo"


def regras_css(texto):
    """Blocos mais internos de uma folha: (linha, seletor, {propriedade: valor})."""
    for m in re.finditer(r"([^{}]*)\{([^{}]*)\}", texto):
        seletor = re.split(r"[;}]", m.group(1))[-1].strip()
        decl = {}
        for parte in m.group(2).split(";"):
            nome, sep, valor = parte.partition(":")
            if sep and nome.strip():
                decl[nome.strip().lower()] = valor.strip()
        if decl:
            yield texto.count("\n", 0, m.start(2)) + 1, " ".join(seletor.split()), decl


def faixas_css(seletor, decl):
    """Devolver [(técnica, lado, trecho)] para as formas de faixa visíveis na regra."""
    achados = []
    inteira = px(decl.get("border", "")) or 0
    for prop, valor in decl.items():
        m = re.fullmatch(r"border-(left|right|inline-start|inline-end|top|block-start)(-width)?", prop)
        if m and not re.search(r"\bnone\b|transparent", valor):
            largura = px(valor)
            if largura is not None and largura >= 2 and largura > inteira:
                achados.append(("borda", "topo" if m.group(1) in ("top", "block-start") else "lateral", f"{prop}:{valor}"))
        if prop == "box-shadow":
            for m in re.finditer(r"inset\s+(-?[\d.]+\w*)\s+(-?[\d.]+\w*)(?:\s+(-?[\d.]+\w*))?", valor):
                x, y, borrao = (px(v or "0") or 0 for v in m.groups())
                if borrao == 0 and x != 0 and y == 0:
                    achados.append(("sombra interna", "lateral", f"{prop}:{valor}"))
                elif borrao == 0 and x == 0 and 0 < y <= 8:
                    achados.append(("sombra interna", "topo", f"{prop}:{valor}"))
        if prop.startswith("background") and "background-size" not in decl and valor.count("gradient(") == 1 and re.search(
                r"linear-gradient\(\s*(?:to (?:right|left)|90deg|270deg|-90deg)[^;]*?\b[2-8]px[^;]*?transparent", valor):
            achados.append(("degradê de parada dura", "lateral", f"{prop}:{valor[:70]}"))
        if prop == "grid-template-columns" and re.match(r"[1-8]px\s", valor):
            achados.append(("coluna estreita", "lateral", f"{prop}:{valor}"))
    pintado = any(p.startswith("background") and not re.search(r"\bnone\b|transparent", v) for p, v in decl.items())
    posicionado = re.search(r"absolute|fixed", decl.get("position", ""))
    largura, altura = px(decl.get("width", "")), px(decl.get("height", ""))
    alto = any(k in decl for k in ("inset-block", "top", "bottom", "inset")) or "100%" in decl.get("height", "") \
        or "stretch" in decl.get("align-self", "")
    largo = any(k in decl for k in ("inset-inline", "left", "right", "inset")) or "100%" in decl.get("width", "")
    pseudo = re.search(r"::?(?:before|after)\b", seletor)
    if pintado and (pseudo and posicionado or not pseudo):
        nome = "pseudo-elemento" if pseudo else "filho estreito"
        if largura is not None and 0 < largura <= 8 and alto and (pseudo or posicionado or "stretch" in str(decl)):
            achados.append((nome, "lateral", f"width:{decl['width']} com fundo e altura total"))
        elif altura is not None and 0 < altura <= 8 and largo and pseudo:
            achados.append((nome, "topo", f"height:{decl['height']} com fundo e largura total"))
    return achados


def analisar(caminhos):
    grupos, ignorados, vistos, familias = {}, {}, set(), []
    estado = {"movimento": None, "reducao": False, "feature": False}

    def achar(grupo, arquivo, linha, regra, trecho, tipo, tecnica="", incerteza=""):
        grupos.setdefault(grupo, []).append({
            "arquivo": Path(arquivo).as_posix(), "linha": linha, "regra": regra[:90], "trecho": trecho[:420],
            "classe": tipo, "tecnica": tecnica,
            "incerteza": incerteza or "análise estática: confirmar na tela renderizada"})

    def familia_de(c, nome):
        for f in familias:
            if f["nome"] == nome or (cromatica(c) and cromatica(f["cor"])
                                     and min(abs(c[0] - f["cor"][0]), 360 - abs(c[0] - f["cor"][0])) <= 12):
                return f
        familias.append({"nome": nome, "cor": c, "usos": []})
        return familias[-1]

    folhas = []
    for raiz in caminhos:
        for p in listar(raiz, ignorados):
            if p.suffix.lower() not in EXTS or p.resolve() in vistos:
                continue
            if p.name.endswith((".min.js", ".min.css")):
                ignorados["minificado"] = ignorados.get("minificado", 0) + 1
                continue
            if p.stat().st_size > 2097152:
                ignorados["maior que 2 MiB"] = ignorados.get("maior que 2 MiB", 0) + 1
                continue
            bruto = p.read_text(encoding="utf-8-sig", errors="replace")
            if re.search(r"@generated|DO NOT EDIT|Code generated by", bruto[:400]):
                ignorados["gerado"] = ignorados.get("gerado", 0) + 1
                continue
            vistos.add(p.resolve())
            texto = sem_comentarios(bruto)
            linhas = texto.splitlines()
            for nome, rx in PADROES:
                for i, s in enumerate(linhas, 1):
                    m = rx.search(s)
                    if m:
                        tipo = "lembrete" if GUIA[nome][0] == "lembrete" else classe(s)
                        achar(nome, p, i, "", m.group(0), tipo, incerteza="busca textual: a ocorrência pode ser legítima")
            if re.search(r"@keyframes|\banimation(?:-name)?\s*:|\btransition\s*:|\banimate-\w", texto) and not estado["movimento"]:
                estado["movimento"] = (p, 1 + texto[:re.search(r"@keyframes|animation|transition|animate-", texto).start()].count("\n"))
            estado["reducao"] |= bool(re.search(r"prefers-reduced-motion|motion-reduce|motion-safe|reduceMotion|isReduceMotionEnabled", texto))
            estado["feature"] |= bool(re.search(r"font-feature-settings|font-variant-numeric|tabular-nums", texto))
            if not re.search(r"\d[ds]vh|\b(?:min-|max-)?h-[ds]vh\b", texto):
                for i, s in enumerate(linhas, 1):
                    m = re.search(r"height\s*:\s*100vh|(?<![\w-])(?:min-)?h-screen(?![\w-])", s)
                    if m:
                        achar("altura-de-tela", p, i, "", m.group(0), "indeterminado")
            for i, s in enumerate(linhas, 1):
                m = re.search(r"(?<![\w(-])((?:min-)?width)\s*:\s*(\d{3,4})px", s)
                if m and int(m.group(2)) >= 600 and "@" not in s:
                    achar("largura-fixa", p, i, "", m.group(0), "indeterminado")
            m = re.search(r"user-scalable\s*=\s*(?:no|0)|maximum-scale\s*=\s*1(?:\.0)?\b", texto)
            if m:
                achar("zoom-bloqueado", p, texto.count("\n", 0, m.start()) + 1, "meta viewport", m.group(0), "funcional")
            if p.suffix.lower() in FOLHAS:
                folhas.append((p, texto, 0))
            else:
                for m in re.finditer(r"<style\b[^>]*>(.*?)</style>", texto, re.S | re.I):
                    folhas.append((p, m.group(1), texto.count("\n", 0, m.start(1))))
                simbolos(p, texto, achar)
                utilitarios(p, linhas, achar, familia_de)
    variaveis = {}
    for p, texto, _ in folhas:
        for _, _, decl in regras_css(texto):
            variaveis.update({k: v for k, v in decl.items() if k.startswith("--")})

    def resolver(valor, fundo=0):
        m = re.search(r"var\(\s*(--[\w-]+)", valor)
        if not m or fundo > 6:
            return cor(valor), None
        alvo = variaveis.get(m.group(1), "")
        c, raiz = resolver(alvo, fundo + 1)
        return c, raiz or (m.group(1) if cor(alvo) else None)

    for p, texto, desloc in folhas:
        for linha, seletor, decl in regras_css(texto):
            linha += desloc
            for tecnica, lado, trecho in faixas_css(seletor, decl):
                achar("faixa", p, linha, seletor, trecho, classe(seletor), f"{tecnica}, {lado}")
            if re.search(r"^(?:none|0)\b", decl.get("outline", "")) and not any(
                    k in decl for k in ("box-shadow", "border", "border-color", "background", "background-color", "outline-offset")):
                achar("foco-removido", p, linha, seletor, "outline:" + decl["outline"], "funcional")
            pilha = decl.get("font-family", "")
            if pilha and not re.search(r"serif|monospace|system-ui|ui-|cursive|fantasy|inherit|var\(|emoji|math", pilha):
                achar("fonte-sem-fallback", p, linha, seletor, "font-family:" + pilha, "funcional")
            for prop, valor in decl.items():
                if not PINTURA.match(prop):
                    continue
                c, raiz = resolver(valor)
                if not cromatica(c):
                    continue
                faixa = bool(faixas_css(seletor, {prop: valor})) or bool(re.search(r"::?(?:before|after)", seletor))
                for parte in seletor.split(","):
                    nome, grupo = ("faixa ou enfeite", "decoração") if faixa else papel(parte.strip(), prop)
                    familia_de(c, raiz or valor)["usos"].append((p, linha, parte.strip(), prop, nome, grupo))
    for f in familias:
        papeis = {}
        for uso in f["usos"]:
            papeis.setdefault((uso[4], uso[5]), []).append(uso)
        grupos_de_papel = {g for _, g in papeis}
        conteudo = [n for n, g in papeis if g == "conteúdo"]
        if len(conteudo) >= 2 and grupos_de_papel & {"interativo", "decoração"}:
            p, linha = f["usos"][0][0], f["usos"][0][1]
            resumo = "; ".join(f"{n}: {', '.join(sorted({u[2] for u in us})[:4])}" for (n, _), us in sorted(papeis.items()))
            achar("cor-em-muitos-papeis", p, linha, f["nome"], f"{len(papeis)} papéis presumidos. {resumo}",
                  "indeterminado", "mesma cor por variável, alias ou matiz vizinho",
                  "papéis inferidos do nome do seletor ou da classe. Seletores não medem área visível")
    if estado["movimento"] and not estado["reducao"]:
        achar("movimento-sem-reducao", estado["movimento"][0], estado["movimento"][1], "", "animação ou transição", "funcional")
    if "estilo-tipografico" in grupos and not estado["feature"]:
        for item in grupos["estilo-tipografico"]:
            item["incerteza"] += ". Nenhum recurso tipográfico numérico foi encontrado nos arquivos lidos"
    return grupos, ignorados, len(vistos)


def simbolos(p, texto, achar):
    """Só prefixos explícitos de rótulos estáticos distintos no mesmo arquivo."""
    rotulos = {}
    linha, pos = 1, 0
    for m in ROTULO_COM_SIMBOLO.finditer(texto):
        linha += texto.count("\n", pos, m.start())
        pos = m.start()
        tag, emoji, icone, rotulo = m.groups()
        rotulos.setdefault(" ".join(rotulo.split()).casefold(), (linha, tag, emoji or icone))
    if len(rotulos) > 1:
        for linha, tag, simbolo in rotulos.values():
            achar("simbolos-em-rotulos", p, linha, "", f"<{tag}> {simbolo}", "indeterminado",
                  incerteza="a repetição no código não revela o sentido nem a frequência na tela")


def utilitarios(p, linhas, achar, familia_de):
    """Classes utilitárias e estilos em objeto: faixas e cor por papel, linha a linha."""
    for i, s in enumerate(linhas, 1):
        dinamico = bool(re.search(r"\$\{|\?\s*[\"'`]|\b(?:cn|clsx|classNames|twMerge)\(", s))
        duvida = "expressão dinâmica: as classes podem variar em execução" if dinamico else ""
        etiqueta = re.findall(r"<([A-Za-z][\w.]*)", s)
        for m in UTIL_FAIXA.finditer(s):
            lado = "topo" if m.group(2) == "t" else "lateral"
            achar("faixa", p, i, m.group(0), m.group(0), classe(m.group(1) + " " + s[:m.start()][-60:]),
                  f"classe utilitária, {lado}", duvida)
        m = re.search(r"shadow-\[inset_-?[1-9]\w*_0", s)
        if m:
            achar("faixa", p, i, m.group(0), m.group(0), classe(s), "sombra interna utilitária, lateral", duvida)
        if re.search(r"before:absolute|after:absolute", s) and re.search(r"(?:before|after):w-(?:0\.5|1|1\.5|2|\[[1-8]px\])(?![\w.])", s):
            achar("faixa", p, i, "before/after", "pseudo-elemento estreito e posicionado", classe(s),
                  "pseudo-elemento utilitário, lateral", duvida)
        m = re.search(r"border(?:Left|Right|InlineStart|InlineEnd|Top)(?:Width)?\s*:\s*[\"'`]?(\d+)", s)
        if m and int(m.group(1)) >= 2:
            achar("faixa", p, i, "estilo em objeto", m.group(0), classe(s), "borda em objeto de estilo, lateral", duvida)
        m = re.search(r"boxShadow\s*:\s*[\"'`]inset\s+-?[1-9]\w*\s+0", s)
        if m:
            achar("faixa", p, i, "estilo em objeto", m.group(0), classe(s), "sombra interna em objeto de estilo", duvida)
        m = re.search(r"<rect\b[^>]*\bwidth=[\"'][1-8][\"'][^>]*\bheight=[\"'](?:100%|\d{2,})", s)
        if m:
            achar("faixa", p, i, "svg rect", m.group(0)[:80], classe(s), "retângulo estreito em SVG, lateral",
                  "pode ser barra de gráfico ou marcador funcional")
        for m in UTIL_COR.finditer(s):
            prefixo, util, nome = m.group(1), m.group(2), m.group(3)
            antes = re.findall(r"<([A-Za-z][\w.]*)", s[:m.start()])
            alvo = (antes[-1] if antes else (etiqueta[0] if etiqueta else "")).lower()
            if "focus" in prefixo or util in ("ring", "outline"):
                papel_, grupo = "foco", "interativo"
            elif re.search(r"aria-|data-\[state|selected|active|checked", prefixo):
                papel_, grupo = "seleção", "interativo"
            elif util == "border" and UTIL_FAIXA.search(s):
                papel_, grupo = "faixa ou enfeite", "decoração"
            elif alvo in ("button", "btn") or "button" in alvo:
                papel_, grupo = "ação", "interativo"
            elif alvo in ("a", "link", "navlink"):
                papel_, grupo = "link ou navegação", "interativo"
            elif re.fullmatch(r"h[1-6]", alvo):
                papel_, grupo = "título", "conteúdo"
            elif alvo in ("svg", "icon", "path") or util in ("fill", "stroke"):
                papel_, grupo = "ícone", "conteúdo"
            elif util == "text":
                papel_, grupo = "texto", "conteúdo"
            elif util in ("from", "via", "to"):
                papel_, grupo = "degradê", "decoração"
            else:
                papel_, grupo = ("fundo", "decoração") if util == "bg" else ("borda", "decoração")
            familia_de(None, nome)["usos"].append((p, i, f"<{alvo or '?'}> {m.group(0)}", util, papel_, grupo))


def main():
    for fluxo in (sys.stdout, sys.stderr):
        fluxo.reconfigure(encoding="utf-8", errors="replace")
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("fontes", nargs="+", type=Path)
    ap.add_argument("--detalhe", action="store_true", help="motivo, alternativa, exceção e todas as ocorrências")
    ap.add_argument("--json", action="store_true", help="imprimir os achados em JSON")
    args = ap.parse_args()
    for raiz in args.fontes:
        if not raiz.exists() or raiz.is_symlink():
            ap.error("use uma pasta ou arquivo existente de interface")
    grupos, ignorados, lidos = analisar(args.fontes)
    limites = ("Análise estática de texto. Não vê estilos computados, temas, estados, imagens nem área visível. "
               "Um indício confirmado na revisão pede correção no componente responsável e nova inspeção dos usos afetados.")
    if args.json:
        print(json.dumps({
            "arquivos_lidos": lidos, "ignorados": ignorados, "limites": limites,
            "grupos": [{"id": g, "natureza": GUIA[g][0], "motivo": GUIA[g][1], "alternativa": GUIA[g][2],
                        "preservar_quando": GUIA[g][3], "ocorrencias": itens} for g, itens in grupos.items()],
        }, ensure_ascii=False, indent=2))
        return 0 if lidos else 1
    ordem = {"defeito funcional provável": 0, "veto editorial": 1, "indício contextual": 2, "lembrete": 3}
    for g in sorted(grupos, key=lambda nome: (ordem[GUIA[nome][0]], nome)):
        itens = grupos[g]
        natureza, motivo, alternativa, preservar = GUIA[g]
        if args.detalhe:
            print(f"[{g}] {natureza} · {len(itens)} ocorrência(s)")
            print(f"  Motivo: {motivo}\n  Alternativa: {alternativa}\n  Preservar quando: {preservar}")
            for item in itens:
                extra = "; ".join(x for x in (item["tecnica"], item["classe"]) if x)
                print(f"  {item['arquivo']}:{item['linha']}  {item['regra']}  {item['trecho']}  ({extra})")
            print(f"  Incerteza: {itens[0]['incerteza']}.")
            continue
        rever = [i for i in itens if "funcional provável" not in i["classe"]] if natureza != "defeito funcional provável" else itens
        resto = len(itens) - len(rever)
        print(f"[{g}] {natureza} · {len(itens)}" + (f" ({resto} com função provável, fora da lista)" if resto else ""))
        por_arquivo = {}
        for item in rever:
            por_arquivo.setdefault(item["arquivo"], []).append(item)
        for arquivo, lista in list(por_arquivo.items())[:6]:
            pontos = ", ".join(f"{i['linha']} {(i['regra'] or i['trecho'])[:48]}".strip() for i in lista[:6])
            print(f"  {arquivo}: {pontos}" + (f" e mais {len(lista) - 6}" if len(lista) > 6 else ""))
        if len(por_arquivo) > 6:
            print(f"  e mais {len(por_arquivo) - 6} arquivo(s)")
    if ignorados:
        print("Não lidos: " + ", ".join(f"{n} {k}" for k, n in sorted(ignorados.items())) + ". Eles ainda afetam a tela.")
    print(f"Arquivos lidos: {lidos}. " + ("" if args.detalhe else "Motivo, alternativa e exceção de cada grupo: --detalhe. ")
          + "Indícios a confirmar na tela. Zero ocorrências não aprova design.")
    return 0 if lidos else 1


if __name__ == "__main__":
    sys.exit(main())
