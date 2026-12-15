"""Optional rendered layer. Interaction tests run only when a local browser starts. Challenge E."""
import json
import tempfile
import unittest
from pathlib import Path

from apoio import FIXTURES, cli, gravar

SITE = FIXTURES / "site"


class AbsenceTests(unittest.TestCase):
    def test_without_a_browser_nothing_is_simulated(self):
        with tempfile.TemporaryDirectory() as tmp:
            r = cli("navegador", SITE / "index.html", "--saida", Path(tmp) / "o", "--navegador", "nenhum")
            self.assertEqual(r.returncode, 1)
            self.assertIn("Nada foi inspecionado", r.stdout + r.stderr)
            self.assertIn("validação visual como pendente", r.stdout + r.stderr)
            self.assertFalse(list(Path(tmp).rglob("*.png")) + list(Path(tmp).rglob("*.json")))

    def test_remote_pages_are_refused(self):
        with tempfile.TemporaryDirectory() as tmp:
            r = cli("navegador", "https://example.com/", "--saida", tmp, "--navegador", "nenhum")
            self.assertEqual(r.returncode, 2)
            self.assertIn("só páginas locais", r.stdout + r.stderr)

    def test_missing_file(self):
        with tempfile.TemporaryDirectory() as tmp:
            self.assertEqual(cli("navegador", Path(tmp) / "nada.html", "--saida", tmp).returncode, 2)


class RenderedTests(unittest.TestCase):
    """What only a rendered page shows: computed stripes, effective fonts, focus, targets, links."""

    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        cls.saida = Path(cls.tmp.name) / "a"
        r = cli("navegador", SITE / "index.html", "--saida", cls.saida, "--seguir", "5", "--json", timeout=180)
        if r.returncode == 1:
            cls.tmp.cleanup()
            raise unittest.SkipTest("no local browser could be started: rendered checks stay pending")
        assert r.returncode == 0, r.stdout + r.stderr
        cls.dados = json.loads(r.stdout)
        cls.inicio = cls.dados["paginas"][0]

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def test_three_stripe_techniques_and_one_functional_border(self):
        faixas = {f["elemento"]: f for f in self.inicio["faixas"]}
        self.assertEqual({e: f["tecnica"] for e, f in faixas.items() if not f["funcional_provavel"]},
                         {"div.painel": "borda", "div.bloco": "pseudo-elemento ::before", "div.caixa": "sombra interna"})
        self.assertTrue(faixas["blockquote"]["funcional_provavel"])

    def test_one_hue_in_several_roles(self):
        roxo = self.inicio["cores"]["270"]["papeis"]
        self.assertGreaterEqual(len(roxo), 4)
        self.assertIn("navegação", roxo)
        self.assertIn("título", roxo)

    def test_declared_font_did_not_load(self):
        titulo = next(f for f in self.inicio["fontes"] if f["elemento"] == "h2")
        self.assertIn("Fonte Inexistente PE", titulo["pilha_declarada"])
        # A família serifada de reserva depende das fontes instaladas no sistema.
        self.assertTrue(titulo["usadas"])
        self.assertNotIn("Fonte Inexistente PE", titulo["usadas"])
        self.assertIs(titulo["primeira_carregou"], False)

    def test_focus_walk(self):
        foco = self.inicio["foco"]
        # The date field has inner stops; the walk must still reach the button after it.
        self.assertEqual((foco["paradas"], foco["interativos"]), (9, 9))
        self.assertIn("button", foco["sem_indicador"])
        self.assertIn({"elemento": "a", "indicador": True, "encoberto": "totalmente"}, foco["encobertos"])

    def test_small_targets(self):
        self.assertIn({"elemento": "button.mini", "largura": 12, "altura": 12}, self.inicio["alvos_pequenos"])

    def test_capture_is_stable_and_comparable(self):
        self.assertTrue(self.inicio["captura"]["estavel"])
        outra = Path(self.tmp.name) / "b"
        self.assertEqual(cli("navegador", SITE / "index.html", "--saida", outra, timeout=180).returncode, 0)
        nome = self.inicio["captura"]["arquivo"]
        self.assertEqual(cli("imagens", self.saida / nome, outra / nome).returncode, 0)
        estreita = Path(self.tmp.name) / "c"
        cli("navegador", SITE / "index.html", "--saida", estreita, "--largura", "390", "--altura", "844", timeout=180)
        r = cli("imagens", self.saida / nome, next(estreita.glob("01-*.png")))
        self.assertEqual(r.returncode, 1)

    def test_followed_links_become_a_second_discovery_source(self):
        gravar(self.saida / "inv.json", [{"id": "inicio", "tela": "Início", "entrada": "/index.html", "perfil": "visita",
                                          "estado": "com dados", "tarefa": "Abrir uma obra", "dispositivos": ["desktop"],
                                          "nova": False, "descobertas": ["pagina:/index.html"]}])
        gravar(self.saida / "ev.json", [{"id": "inicio", "dispositivo": "desktop", "status": "pendente",
                                         "motivo": "ainda não inspecionada"}])
        self.assertEqual(cli("descobrir", "codigo", SITE, "--saida", self.saida / "codigo.json").returncode, 0)
        r = cli("cobertura", self.saida / "inv.json", self.saida / "ev.json", "--completo", "--json", "--descobertas",
                self.saida / "codigo.json", self.saida / "descobertas-navegacao.json")
        conc = json.loads(r.stdout)["conciliacao"]
        self.assertEqual(conc["familias"], ["estrutura", "navegacao"])
        self.assertIn("pagina:/arquivo-morto.html", conc["so_em"]["codigo"])
        self.assertIn("pagina:/obra.html", conc["sem_destino"])
        self.assertEqual(r.returncode, 1)


if __name__ == "__main__":
    unittest.main()
