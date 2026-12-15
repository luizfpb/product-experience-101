"""Portable checks for the source distribution. Python 3.10+, standard library."""
from copy import deepcopy
import json
from pathlib import Path
import re
import struct
import subprocess
import sys
import tempfile
import unittest
import zlib

ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / "skills" / "product-experience-101"
ASSETS = SKILL / "assets"


def read_json(name):
    return json.loads((ASSETS / name).read_text(encoding="utf-8"))


def cli(name, *args):
    return subprocess.run(
        [sys.executable, "-X", "utf8", str(SKILL / "scripts" / (name + ".py")), *map(str, args)],
        encoding="utf-8", capture_output=True, timeout=15, check=False,
    )


def png(color):
    """A tiny synthetic RGB PNG for file checks, never a product screenshot."""
    def chunk(kind, payload):
        return (struct.pack(">I", len(payload)) + kind + payload
                + struct.pack(">I", zlib.crc32(kind + payload)))
    header = struct.pack(">IIBBBBB", 1, 1, 8, 2, 0, 0, 0)
    return (bytes.fromhex("89504e470d0a1a0a") + chunk(b"IHDR", header)
            + chunk(b"IDAT", zlib.compress(bytes([0, color, 0, 0]))) + chunk(b"IEND", b""))


class DistributionTests(unittest.TestCase):
    def test_entry(self):
        files = list((ROOT / "skills").rglob("SKILL.md"))
        self.assertEqual(files, [SKILL / "SKILL.md"])
        body = files[0].read_text(encoding="utf-8")
        header = body.split("---", 2)[1].splitlines()
        self.assertIn("name: " + SKILL.name, header)
        desc = next(line for line in header if line.startswith("description: "))
        self.assertTrue(30 < len(desc) <= 1024)
        self.assertLess(len(body.splitlines()), 500)

    def test_links(self):
        pages = [*ROOT.glob("*.md"), *(ROOT / "docs").rglob("*.md"), *SKILL.rglob("*.md")]
        for page in pages:
            for dest in re.findall(r"\]\(([^)]+)\)", page.read_text(encoding="utf-8")):
                if dest.startswith(("https://", "#")):
                    continue
                target = (page.parent / dest.split("#")[0]).resolve()
                boundary = SKILL if SKILL in page.parents else ROOT
                self.assertIn(boundary, target.parents, str(target))
                self.assertTrue(target.exists(), f"{page.name} -> {dest}")

    def test_license_copies(self):
        text = (ROOT / "LICENSE").read_text(encoding="utf-8")
        self.assertEqual(text, (SKILL / "LICENSE").read_text(encoding="utf-8"))
        self.assertIn("@luizfpb", text)
        self.assertIn("MIT License", text)

    def test_series(self):
        samples = read_json("serie.json")["observacoes"]
        first, zero, absent, baseline, _, last = samples
        self.assertNotEqual(first["definicao"], last["definicao"])
        self.assertEqual(baseline["definicao"], last["definicao"])
        self.assertEqual(last["tarefas"] - first["tarefas"], 36)
        self.assertEqual(last["mediana_ms"] - first["mediana_ms"], -24)
        self.assertAlmostEqual(last["conclusao_pct"] - baseline["conclusao_pct"], 2.5)
        self.assertEqual(zero["tarefas"], 0)
        self.assertIsNone(zero["conclusao_pct"])
        self.assertIsNone(absent["mediana_ms"])

    def test_examples_are_incomplete(self):
        result = cli("cobertura", ASSETS / "inventario.json", ASSETS / "evidencias.json")
        self.assertEqual(result.returncode, 1)
        self.assertIn("0/2", result.stdout)

    def test_scanner(self):
        with tempfile.TemporaryDirectory() as folder:
            ui = Path(folder) / "screen.tsx"
            ui.write_text('<Card className="from-violet-500 bg-grid">Next level</Card>\n'
                          'font-family: Inter; background: radial-gradient(red, blue);', encoding="utf-8")
            result = cli("sinais", folder)
            self.assertEqual(result.returncode, 0)
            for group in ("trama", "camadas", "estilo-tipografico", "paleta",
                          "cartoes-e-capsulas", "texto-generico"):
                self.assertIn(group, result.stdout)
            ui.write_text("<button>Retomar tarefa</button>", encoding="utf-8")
            self.assertNotIn("screen.tsx", cli("sinais", folder).stdout)

    def test_no_eligible_files(self):
        with tempfile.TemporaryDirectory() as folder:
            self.assertEqual(cli("sinais", folder).returncode, 1)


class EvidenceTests(unittest.TestCase):
    def setUp(self):
        work = tempfile.TemporaryDirectory()
        self.addCleanup(work.cleanup)
        self.work = Path(work.name)
        self.inventory = read_json("inventario.json")
        self.rows = []
        for i, device in enumerate(self.inventory[0]["dispositivos"]):
            self.rows.append(dict(
                id=self.inventory[0]["id"], dispositivo=device, status="verificada",
                decisao="redesenhada", destino="Lista", antes="0.png", depois=f"{i+1}.png",
                mudanca="Preservar consulta", teste="Retorno com teclado", revisao="Foco visível",
            ))
        for i in range(3):
            (self.work / f"{i}.png").write_bytes(png(i))

    def check(self, expected, fragment="", **changes):
        rows = deepcopy(self.rows)
        if changes:
            rows[0].update(changes)
        paths = [self.work / "inventory.json", self.work / "records.json"]
        for path, obj in zip(paths, (self.inventory, rows)):
            path.write_text(json.dumps(obj), encoding="utf-8")
        result = cli("cobertura", *paths)
        output = result.stdout + result.stderr
        self.assertNotIn("Traceback", output)
        self.assertEqual(result.returncode, expected, output)
        self.assertIn(fragment, output)

    def test_complete(self):
        self.check(0, "2/2")

    def test_missing_device(self):
        self.rows.pop()
        self.check(1, "1/2")

    def test_duplicate_row(self):
        self.rows.append(self.rows[0])
        self.check(2, "duplicado")

    def test_preview_is_not_complete(self):
        self.check(1, "1/2", status="previa")

    def test_blocked(self):
        self.check(1, "Bloqueios: 1", status="bloqueada", motivo="Falta conta de teste")

    def test_same_png(self):
        self.check(2, "idênticas", depois="0.png")

    def test_same_across_devices(self):
        self.check(2, "dispositivos diferentes", depois="2.png")

    def test_kept_requires_reason(self):
        self.check(2, "justificativa", decisao="mantida", depois="0.png")
        self.check(0, "2/2", decisao="mantida", depois="0.png", justificativa="Fluxo preservado")

    def test_new_requires_inventory(self):
        self.check(2, "incompatível", decisao="nova")

    def test_invalid_image(self):
        (self.work / "1.png").write_bytes(png(1)[:-12])
        self.check(2, "incompleta")

    def test_invalid_location(self):
        self.check(2, "pasta", depois="../outside.png")

    def test_other_platform(self):
        self.inventory[0]["dispositivos"][0] = "tv"
        self.check(0, "2/2", dispositivo="tv")

    def test_blank_device(self):
        self.inventory[0]["dispositivos"][0] = ""
        self.check(2, "dispositivos inválidos")


if __name__ == "__main__":
    unittest.main()
