"""Screenshot identity by pixels, not by file bytes."""
import json
import tempfile
import unittest
from pathlib import Path

from apoio import cli, png

A = [(10, 20, 30), (40, 50, 60), (70, 80, 90), (100, 110, 120)]


class PixelTests(unittest.TestCase):
    def comparar(self, antes, depois):
        with tempfile.TemporaryDirectory() as tmp:
            a, b = Path(tmp) / "a.png", Path(tmp) / "b.png"
            a.write_bytes(antes)
            b.write_bytes(depois)
            r = cli("imagens", a, b, "--json")
            return r.returncode, (json.loads(r.stdout) if r.stdout.strip().startswith("{") else r.stdout + r.stderr)

    def test_metadata_filter_and_compression_do_not_count(self):
        antes, depois = png(A, 2), png(A, 2, comment=b"segunda versao", level=1, filtro=1)
        self.assertNotEqual(antes, depois)
        codigo, r = self.comparar(antes, depois)
        self.assertEqual(codigo, 0)
        self.assertEqual((r["bytes_iguais"], r["pixels_iguais"]), (False, True))

    def test_one_pixel_changed(self):
        codigo, r = self.comparar(png(A, 2), png(A[:3] + [(0, 0, 0)], 2))
        self.assertEqual(codigo, 1)
        self.assertEqual((r["pixels_iguais"], r["pixels_diferentes"], r["total_pixels"]), (False, 1, 4))
        self.assertEqual(r["regiao"], [1, 1, 1, 1])

    def test_different_sizes(self):
        codigo, r = self.comparar(png(A, 2), png(A, 4))
        self.assertEqual(codigo, 1)
        self.assertFalse(r["mesmas_dimensoes"])

    def test_not_a_png(self):
        codigo, r = self.comparar(png(A, 2), b"GIF89a")
        self.assertEqual(codigo, 2)
        self.assertIn("cabeçalho PNG ausente", r)

    def test_undecodable_png_is_a_declared_limit(self):
        """16-bit depth is valid PNG but outside the small decoder: say so instead of guessing."""
        bruto = bytearray(png(A, 2))
        bruto[24] = 16  # bit depth byte inside IHDR; CRC no longer matches or depth unsupported
        codigo, r = self.comparar(png(A, 2), bytes(bruto))
        self.assertEqual(codigo, 2)


if __name__ == "__main__":
    unittest.main()
