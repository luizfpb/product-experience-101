"""Localizar indícios para revisão de UI. Não classificar autoria, gosto ou qualidade."""
from pathlib import Path
import argparse
import re
import sys

EXTS = {".css", ".scss", ".sass", ".less", ".tsx", ".jsx", ".ts", ".js", ".mjs", ".vue",
        ".html", ".svelte", ".astro", ".svg", ".xaml", ".qml", ".xml", ".razor", ".hbs", ".cshtml", ".dart", ".kt", ".swift"}
IGNORAR = {"vendor", "node_modules", "coverage", "build", "dist", "out", "target",
           "__pycache__", "generated", "storybook-static"}
REGRAS = {
    "trama": r"(?:bg|background|hero|surface|pattern|mask)[-_ ]?(?:grid|dots?|mesh|blueprint)|(?:grid|dots?|mesh|blueprint)[-_ ]?(?:bg|background|pattern|overlay)|<pattern\b|repeating-(?:linear|radial)-gradient|linear-gradient[^;{}]*?linear-gradient",
    "camadas": r"radial-gradient|(?:linear|conic)-gradient|bg-(?:gradient|linear|radial|conic)-|feGaussianBlur|backdrop-filter|backdrop-blur|text-transparent\b",
    "estilo-tipografico": r"\b(?:Inter|Geist|Manrope|Poppins|Space Grotesk|Space_Grotesk)\b|tracking-(?:widest|wider)|letter-spacing\s*:\s*(?:0?\.[12]\d*em|[2-9]px)",
    "paleta": r"\b(?:from|to|via|bg|text)-(?:violet|purple|cyan|indigo|fuchsia|lime)-\d|#(?:6366f1|8b5cf6|a855f7|06b6d4|00ffff|a3e635)\b",
    "cartoes-e-capsulas": r"<(?:Card|Badge|Pill|StatCard|MetricCard)\b|rounded-(?:full|[23]xl)|border-radius\s*:\s*(?:999|50%)",
    "texto-generico": r"desbloqueie (?:o |seu )?potencial|eleve (?:sua|seu)|próximo nível|revolucione|experiência única|insights poderosos|potencializado por ia|tudo em um só lugar|unlock your potential|elevate your|next level|powered by ai"
}
PADROES = [(k, re.compile(v, re.I)) for k,v in REGRAS.items()]

def listar(raiz):
    if raiz.is_file():
        yield raiz
        return
    for p in sorted(raiz.iterdir()):
        if p.name.startswith(".") or p.name in IGNORAR or p.is_symlink():
            continue
        if p.is_dir():
            yield from listar(p)
        elif p.is_file():
            yield p

def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('fontes', nargs='+', type=Path)
    args=ap.parse_args()
    vistos = set()
    for raiz in args.fontes:
        if not raiz.exists() or raiz.is_symlink():
            ap.error("use uma pasta ou arquivo existente de interface")
        for p in listar(raiz):
            if (p.suffix.lower() not in EXTS or p.name.endswith((".min.js", ".min.css"))
                    or p.stat().st_size > 2097152 or p.resolve() in vistos):
                continue
            vistos.add(p.resolve())
            linhas = p.read_text(encoding='utf-8-sig',errors='replace').splitlines()
            for nome, rx in PADROES:
                nums = [i for i,s in enumerate(linhas,1) if rx.search(s)]
                if nums:
                    print(f"{p}:{','.join(map(str,nums[:10]))}  {nome} (total {len(nums)})")
    print("Arquivos lidos:",len(vistos))
    print("Revisar no contexto, inclusive estilos dinâmicos e tema escuro. Zero ocorrências não aprova design.")
    return 0 if vistos else 1

if __name__ == "__main__":
    sys.exit(main())
