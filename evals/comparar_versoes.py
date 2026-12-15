"""Rodar os casos executáveis contra duas cópias da skill e mostrar os resultados lado a lado.

Uso:
  python comparar_versoes.py PASTA_DA_REFERENCIA PASTA_DA_CANDIDATA

Cada pasta é uma cópia de skills/product-experience-101. Para obter a referência:
  git archive v0.1.0 skills/product-experience-101 | tar -x -C PASTA_TEMPORARIA

Tudo é sintético e criado em pasta temporária. O roteiro cobre só o que os
scripts decidem sozinhos. O comportamento do agente é avaliado à parte.
"""
import json
from pathlib import Path
import struct
import subprocess
import sys
import tempfile
import zlib

CSS = """:root { --primary:#6d28d9 }
nav a, h2, .tag, .value, .glyph, .meta { color:var(--primary) }
.panel { border-inline-start:4px solid var(--primary) }
.block::before { content:""; position:absolute; inset-block:0; inset-inline-start:0; width:4px; background:var(--primary) }
.box { box-shadow:inset 4px 0 0 var(--primary) }
"""


def cli(skill, nome, *args):
    alvo = skill / "scripts" / (nome + ".py")
    if not alvo.is_file():
        return None
    return subprocess.run([sys.executable, "-X", "utf8", str(alvo), *map(str, args)],
                          encoding="utf-8", capture_output=True, timeout=60, check=False)


def png(cor, comentario=None):
    def chunk(tipo, dados):
        return struct.pack(">I", len(dados)) + tipo + dados + struct.pack(">I", zlib.crc32(tipo + dados))
    extra = chunk(b"tEXt", b"Comment\0" + comentario) if comentario else b""
    return (bytes.fromhex("89504e470d0a1a0a") + chunk(b"IHDR", struct.pack(">IIBBBBB", 1, 1, 8, 2, 0, 0, 0)) + extra
            + chunk(b"IDAT", zlib.compress(bytes([0, cor, 0, 0]))) + chunk(b"IEND", b""))


def gravar(caminho, dados):
    caminho.write_text(json.dumps(dados, ensure_ascii=False), encoding="utf-8")


def linha(ident, **extra):
    return {"id": ident, "dispositivo": "desktop", "status": "verificada", "decisao": "redesenhada",
            "destino": "/" + ident, "revisao": "local", "antes": "a.png", "depois": "b.png",
            "problema": "O resumo do dia ficava abaixo de quatro cartões sem relação com a tarefa",
            "mudanca": "O resumo do dia abre a tela e os cartões viraram uma lista de pendências",
            "teste": "Percurso do resumo até a primeira pendência com teclado e leitor de tela", **extra}


def casos(skill, base):
    """Devolver pares (descrição, resultado) para uma cópia da skill."""
    saida = []
    (base / "c1").mkdir()
    (base / "c1" / "tema.css").write_text(CSS, encoding="utf-8")
    r = cli(skill, "sinais", base / "c1")
    saida.append(("Uma cor em sete papéis e três técnicas de faixa lateral",
                  f"faixas apontadas: {r.stdout.count('decorativo provável') if 'faixa' in r.stdout else 0}; "
                  f"cor em muitos papéis: {'sim' if 'cor-em-muitos-papeis' in r.stdout else 'não'}"))
    (base / "c2").mkdir()
    (base / "c2" / "a.css").write_text("body { font-family: Inter, system-ui, sans-serif }\n", encoding="utf-8")
    r = cli(skill, "sinais", base / "c2")
    saida.append(("Fonte comum declarada, sem mais nada",
                  "lembrete, com motivo e quando preservar" if "lembrete" in r.stdout else "ocorrência sem classificação"))

    c3 = base / "c3"
    for rota in ("inicio", "equipe/permissoes", "conta/exportar"):
        (c3 / "app" / rota).mkdir(parents=True)
        (c3 / "app" / rota / "page.tsx").write_text("export default function P() { return <main /> }\n", encoding="utf-8")
    (c3 / "notas.txt").write_text("/inicio | Menu > Início\n/equipe/permissoes | Menu > Equipe\n"
                                  "/conta/exportar | Avatar > Exportar\n", encoding="utf-8")
    (c3 / "a.png").write_bytes(png(1))
    (c3 / "b.png").write_bytes(png(2))
    gravar(c3 / "inv.json", [{"id": "inicio", "tela": "Início", "entrada": "/inicio", "perfil": "membro",
                              "estado": "com dados", "tarefa": "Ver o resumo do dia", "dispositivos": ["desktop"],
                              "nova": False, "descobertas": ["rota:/inicio"]}])
    gravar(c3 / "ev.json", [linha("inicio")])
    r = cli(skill, "cobertura", c3 / "inv.json", c3 / "ev.json")
    saida.append(("Três rotas, inventário declara uma: modo simples", f"código {r.returncode}"))
    if cli(skill, "descobrir", "codigo", c3 / "app", "--saida", c3 / "c.json") is None:
        saida.append(("Mesmo caso com descobertas independentes", "sem modo integral nem coletor"))
    else:
        cli(skill, "descobrir", "manual", c3 / "notas.txt", "--tipo", "navegacao", "--fonte", "percurso",
            "--saida", c3 / "n.json")
        r = cli(skill, "cobertura", c3 / "inv.json", c3 / "ev.json", "--completo", "--descobertas", c3 / "c.json",
                c3 / "n.json", "--base", c3 / "inv.json")
        saida.append(("Mesmo caso com descobertas independentes",
                      f"código {r.returncode}; descobertas sem destino: {r.stdout.count('  Sem destino: ')}"))

    c4 = base / "c4"
    c4.mkdir()
    (c4 / "a.png").write_bytes(png(1))
    gravar(c4 / "inv.json", [{"id": "inicio", "tela": "Início", "entrada": "/inicio", "perfil": "membro",
                              "estado": "com dados", "tarefa": "Ver o resumo do dia", "dispositivos": ["desktop"],
                              "nova": False}])
    gravar(c4 / "ev.json", [linha("inicio", decisao="mantida", depois="a.png", justificativa="Já está boa")])
    r = cli(skill, "cobertura", c4 / "inv.json", c4 / "ev.json")
    saida.append(("Tela mantida com justificativa genérica e sem alternativa: modo simples", f"código {r.returncode}"))
    r = cli(skill, "cobertura", c4 / "inv.json", c4 / "ev.json", "--completo")
    saida.append(("Mesmo caso no modo integral",
                  "modo inexistente" if r.returncode == 2 and "unrecognized" in r.stderr else
                  f"código {r.returncode}; pede alternativa: {'sim' if 'alternativa' in r.stdout else 'não'}"))

    c5 = base / "c5"
    c5.mkdir()
    (c5 / "a.png").write_bytes(png(7))
    (c5 / "b.png").write_bytes(png(7, b"depois"))
    gravar(c5 / "inv.json", [{"id": "inicio", "tela": "Início", "entrada": "/inicio", "perfil": "membro",
                              "estado": "com dados", "tarefa": "Ver o resumo do dia", "dispositivos": ["desktop"],
                              "nova": False}])
    gravar(c5 / "ev.json", [linha("inicio")])
    r = cli(skill, "cobertura", c5 / "inv.json", c5 / "ev.json")
    saida.append(("Antes e depois com os mesmos pixels e metadado diferente", f"código {r.returncode}"))
    return saida


def main():
    for fluxo in (sys.stdout, sys.stderr):
        fluxo.reconfigure(encoding="utf-8", errors="replace")
    if len(sys.argv) != 3 or not all((Path(p) / "scripts" / "sinais.py").is_file() for p in sys.argv[1:]):
        print(__doc__, file=sys.stderr)
        return 2
    colunas = []
    for pasta in sys.argv[1:]:
        with tempfile.TemporaryDirectory() as tmp:
            colunas.append(casos(Path(pasta).resolve(), Path(tmp)))
    print("| Caso | Referência | Candidata |")
    print("| --- | --- | --- |")
    for (nome, antes), (_, depois) in zip(*colunas):
        print(f"| {nome} | {antes} | {depois} |")
    return 0


if __name__ == "__main__":
    sys.exit(main())
