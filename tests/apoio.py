"""Shared helpers for the test modules. Python 3.10+, standard library."""
import json
from pathlib import Path
import shutil
import struct
import subprocess
import sys
import zlib

ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / "skills" / "product-experience-101"
SCRIPTS = SKILL / "scripts"
ASSETS = SKILL / "assets"
FIXTURES = ROOT / "tests" / "fixtures"
EXEMPLO = ASSETS / "exemplo-integral"


def cli(name, *args, scripts=SCRIPTS, cwd=None, timeout=60):
    return subprocess.run(
        [sys.executable, "-X", "utf8", str(Path(scripts) / (name + ".py")), *map(str, args)],
        encoding="utf-8", capture_output=True, timeout=timeout, check=False, cwd=cwd,
    )


def png(pixels, width=1, comment=None, level=6, filtro=0):
    """Synthetic RGB PNG from a flat list of (r, g, b). Never a product screenshot."""
    def chunk(kind, payload):
        return struct.pack(">I", len(payload)) + kind + payload + struct.pack(">I", zlib.crc32(kind + payload))
    height = len(pixels) // width
    raw = b""
    for y in range(height):
        linha = bytes(c for p in pixels[y * width:(y + 1) * width] for c in p)
        if filtro == 1:  # Sub: each byte minus the byte one pixel to the left
            linha = bytes((b - (linha[i - 3] if i >= 3 else 0)) & 255 for i, b in enumerate(linha))
        raw += bytes([filtro]) + linha
    extra = chunk(b"tEXt", b"Comment\0" + comment) if comment else b""
    return (bytes.fromhex("89504e470d0a1a0a") + chunk(b"IHDR", struct.pack(">IIBBBBB", width, height, 8, 2, 0, 0, 0))
            + extra + chunk(b"IDAT", zlib.compress(raw, level)) + chunk(b"IEND", b""))


def gravar(caminho, dados):
    caminho.write_text(json.dumps(dados, ensure_ascii=False, indent=1), encoding="utf-8", newline="\n")


class Caso:
    """A complete, valid integral record built over the shipped example. Tests then break one thing."""

    FONTES = ("descobertas-codigo.json", "descobertas-navegacao.json")

    def __init__(self, pasta):
        self.pasta = Path(pasta)
        shutil.copytree(EXEMPLO, self.pasta, dirs_exist_ok=True)
        self.inv = json.loads((self.pasta / "inventario.json").read_text(encoding="utf-8"))
        revisoes = self.rodar("--json", gravar_antes=False)
        self.rev = json.loads(revisoes.stdout)["compartilhados"]
        self.ev = []
        n = 0
        for item in self.inv["superficies"]:
            for dispositivo in item["dispositivos"]:
                n += 1
                nome = f"{item['id']}-{dispositivo}"
                (self.pasta / f"{nome}-antes.png").write_bytes(png([(n, 0, 0)]))
                (self.pasta / f"{nome}-depois.png").write_bytes(png([(n, 200, 0)]))
                self.ev.append(self.linha(item, dispositivo, nome))

    def linha(self, item, dispositivo, nome):
        i, tarefa = item["id"], item["tarefa"].lower()
        row = {
            "id": i, "dispositivo": dispositivo, "status": "verificada", "decisao": "redesenhada",
            "destino": item["entrada"], "revisao": "candidata local",
            "problema": f"Em {item['tela']}, a tarefa de {tarefa} exigia procurar a ação fora da área de leitura",
            "mudanca": f"{item['tela']}: a ação principal para {tarefa} ficou junto ao conteúdo que ela afeta",
            "teste": f"Percurso de {tarefa} em {dispositivo}, com teclado e com dados extremos, até o estado final",
            "antes": nome + "-antes.png", "depois": nome + "-depois.png", "dependencias": dict(self.rev),
        }
        if i == "inicio":
            row.update(decisao="mantida", depois=nome + "-antes.png",
                       justificativa="Os dois destinos já aparecem na primeira dobra e respondem em um toque",
                       alternativa="Painel inicial com as obras recentes e os convites pendentes em colunas",
                       comparacao="No teste com dez obras a lista recente empurrou Equipe para fora da dobra do celular")
        if i == "convites-antigos":
            row.update(decisao="integrada", destino="Equipe > aba Convites", acoes_destino={
                "Enviar convite": "Equipe > aba Convites > Enviar convite",
                "Cancelar convite": "Equipe > aba Convites > menu do convite > Cancelar"})
        return row

    def par(self, ident, dispositivo=None):
        return next(r for r in self.ev if r["id"] == ident and dispositivo in (None, r["dispositivo"]))

    def superficie(self, ident):
        return next(s for s in self.inv["superficies"] if s["id"] == ident)

    def remover(self, ident, dispositivo=None):
        """Drop a surface, or one device of it, from inventory and evidence."""
        if dispositivo is None:
            self.inv["superficies"] = [s for s in self.inv["superficies"] if s["id"] != ident]
        else:
            self.superficie(ident)["dispositivos"].remove(dispositivo)
        self.ev = [r for r in self.ev if r["id"] != ident or dispositivo not in (None, r["dispositivo"])]

    def rodar(self, *extra, fontes=FONTES, base="inventario-base.json", completo=True, gravar_antes=True):
        if gravar_antes:
            gravar(self.pasta / "inventario.json", self.inv)
            gravar(self.pasta / "evidencias.json", self.ev)
        args = [self.pasta / "inventario.json", self.pasta / "evidencias.json"]
        if completo:
            args.append("--completo")
        if fontes:
            args += ["--descobertas", *(self.pasta / f for f in fontes)]
        if base:
            args += ["--base", self.pasta / base]
        return cli("cobertura", *args, *extra)
