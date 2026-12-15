"""Medidas determinísticas de um resultado, sem julgamento de qualidade.

Uso:
  python medir.py MATERIAL_ORIGINAL RESULTADO --skill PASTA_DA_SKILL_CANDIDATA [--json]

Compara a pasta entregue com o material original: arquivos alterados, criados e
removidos, páginas tocadas sobre páginas existentes e contagem de indícios do
leitor estático antes e depois. O mesmo instrumento mede as duas versões. Os
números descrevem o que mudou. Não dizem se ficou melhor.
"""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess
import sys


def arvore(pasta):
    saida = {}
    for p in sorted(pasta.rglob("*")):
        if p.is_file() and not any(parte.startswith(".") for parte in p.relative_to(pasta).parts):
            saida[p.relative_to(pasta).as_posix()] = hashlib.sha256(p.read_bytes().replace(b"\r\n", b"\n")).hexdigest()
    return saida


def indicios(skill, pasta):
    r = subprocess.run([sys.executable, "-X", "utf8", str(skill / "scripts" / "sinais.py"), str(pasta), "--json"],
                       capture_output=True, encoding="utf-8", check=False, timeout=120)
    if r.returncode != 0:
        return None
    return {g["id"]: len(g["ocorrencias"]) for g in json.loads(r.stdout)["grupos"]}


def main():
    for fluxo in (sys.stdout, sys.stderr):
        fluxo.reconfigure(encoding="utf-8", errors="replace")
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("original", type=Path)
    ap.add_argument("resultado", type=Path)
    ap.add_argument("--skill", type=Path, required=True)
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args()
    if not args.original.is_dir() or not args.resultado.is_dir():
        print("Erro: informe duas pastas existentes", file=sys.stderr)
        return 2
    antes, depois = arvore(args.original), arvore(args.resultado)
    paginas = [n for n in antes if n.endswith((".html", ".htm"))]
    alterados = sorted(n for n in antes if n in depois and antes[n] != depois[n])
    medida = {
        "alterados": alterados, "criados": sorted(set(depois) - set(antes)), "removidos": sorted(set(antes) - set(depois)),
        "paginas_originais": len(paginas),
        "paginas_alteradas_ou_removidas": sum(1 for n in paginas if n in alterados or n not in depois),
        "sem_alteracao": antes == depois,
        "indicios_antes": indicios(args.skill, args.original), "indicios_depois": indicios(args.skill, args.resultado),
    }
    if args.json:
        print(json.dumps(medida, ensure_ascii=False, indent=1))
    else:
        for chave, valor in medida.items():
            print(f"{chave}: {valor}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
