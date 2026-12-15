"""Sortear, por caso e tentativa, qual pasta (X ou Y) recebe a referência e qual recebe a candidata.

Uso:
  python sortear.py --semente 20260309 --saida PASTA_FORA_DO_ALCANCE_DE_QUEM_JULGA

Grava chave-selada.json na pasta indicada e imprime só o resumo SHA-256 da chave,
para registrar antes do julgamento e conferir depois. Quem julga não abre a chave.
"""
import argparse
import hashlib
import json
from pathlib import Path
import random
import sys


def main():
    for fluxo in (sys.stdout, sys.stderr):
        fluxo.reconfigure(encoding="utf-8", errors="replace")
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--semente", type=int, required=True)
    ap.add_argument("--saida", type=Path, required=True)
    ap.add_argument("--casos", type=Path, default=Path(__file__).with_name("casos.json"))
    args = ap.parse_args()
    casos = json.loads(args.casos.read_text(encoding="utf-8"))["casos"]
    sorteio = random.Random(args.semente)
    chave = {"semente": args.semente, "atribuicoes": []}
    for caso in casos:
        for tentativa in range(1, caso["tentativas"] + 1):
            x = sorteio.choice(["referencia", "candidata"])
            chave["atribuicoes"].append({"caso": caso["id"], "tentativa": tentativa, "X": x,
                                         "Y": "candidata" if x == "referencia" else "referencia"})
    texto = json.dumps(chave, ensure_ascii=False, indent=1) + "\n"
    args.saida.mkdir(parents=True, exist_ok=True)
    (args.saida / "chave-selada.json").write_text(texto, encoding="utf-8", newline="\n")
    print("Atribuições sorteadas:", len(chave["atribuicoes"]))
    print("SHA-256 da chave:", hashlib.sha256(texto.encode("utf-8")).hexdigest())
    return 0


if __name__ == "__main__":
    sys.exit(main())
