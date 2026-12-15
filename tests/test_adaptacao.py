"""Device adaptation and spatial use.

Three kinds of test live here, on purpose:
- RuleTests: geometry rules over synthetic measurements, no browser needed.
- GeometryTests: the same rules over pages rendered at several sizes (skipped without a browser).
- BehaviourTests: states reached by a scripted route (skipped without a browser).
Whether a composition is good remains a judgment these tests do not make.
"""
import json
import sys
import tempfile
import unittest
from pathlib import Path

from apoio import FIXTURES, SCRIPTS, cli, gravar

sys.path.insert(0, str(SCRIPTS))
import navegador  # noqa: E402

CASOS = FIXTURES / "adaptacao"
CELULAR, TABLET, MONITOR = "390x844", "820x1180", "2560x1440"


def medida(largura, altura, **mudancas):
    """A neutral measurement: full-width content, nothing wrong."""
    base = {"largura": largura, "altura": altura, "altura_do_documento": altura, "meta_viewport": True,
            "assinatura": {"colunas": 1, "navegacao": "ausente"}, "faixa_de_conteudo": [16, largura - 16],
            "inicio_do_conteudo": 80, "palavras_de_leitura": 40, "campos": 0, "linhas_de_dados": 0, "barras_presas": 0,
            "rolagem_horizontal": [], "fora_da_tela": [], "encobertos": [], "colisoes": [], "cortados": [],
            "caixas_vazias": [], "colunas_estreitas": [], "linhas_longas": [], "tabelas": [], "lista": None,
            "alvos_pequenos": [], "controles_altos": [], "controles_esticados": [], "titulo_px": 28, "titulo_y": 40,
            "acoes": [], "alternadores": 0, "estado": {"dialogos": 0, "invalidos": 0, "avisos": []}}
    base.update(mudancas)
    return base


def ids(lista):
    return {a["id"] for a in lista}


class RuleTests(unittest.TestCase):
    def test_sizes_accept_sets_and_pairs_without_repeats(self):
        self.assertEqual(navegador.ler_tamanhos("celular,390x844,1440x900")[-1], (1440, 900))
        self.assertEqual(len(navegador.ler_tamanhos("repertorio")), 14)
        self.assertEqual(len(navegador.ler_tamanhos("essencial,essencial")), len(navegador.PRESETS["essencial"]))
        for errado in ("largo", "10x10", "1440"):
            with self.assertRaises(ValueError):
                navegador.ler_tamanhos(errado)

    def test_three_device_categories(self):
        self.assertEqual([navegador.categoria(w) for w in (320, 599, 600, 1199, 1200, 3440)],
                         ["celular", "celular", "tablet", "tablet", "desktop", "desktop"])

    def test_a_neutral_measurement_raises_nothing(self):
        for w, h in ((390, 844), (820, 1180), (1440, 900), (3440, 1440)):
            self.assertEqual(navegador.achados(medida(w, h)), [])

    def test_dense_app_in_a_narrow_strip_of_a_large_monitor(self):
        estreito = medida(2560, 1440, faixa_de_conteudo=[920, 1640], linhas_de_dados=24, altura_do_documento=2600)
        self.assertEqual(ids(navegador.achados(estreito)), {"largura-ociosa"})

    def test_reading_column_and_short_content_are_left_alone(self):
        texto = medida(2560, 1440, faixa_de_conteudo=[940, 1620], palavras_de_leitura=900, altura_do_documento=4000)
        curto = medida(2560, 1440, faixa_de_conteudo=[920, 1640], campos=3)
        self.assertEqual(navegador.achados(texto), [])
        self.assertEqual(navegador.achados(curto), [])

    def test_phone_checks_do_not_apply_to_wide_screens(self):
        grande = {"controles_altos": [{"elemento": "button", "altura": 104}], "titulo_px": 56}
        self.assertEqual(ids(navegador.achados(medida(390, 844, **grande))), {"componente-grande"})
        self.assertEqual(navegador.achados(medida(1440, 900, **grande)), [])

    def test_stretched_controls_only_count_beyond_the_phone(self):
        largo = {"controles_esticados": [{"elemento": "input", "largura": 760}]}
        self.assertEqual(ids(navegador.achados(medida(820, 1180, **largo))), {"controle-esticado"})
        self.assertEqual(navegador.achados(medida(390, 844, **largo)), [])

    def test_tablet_that_repeats_the_phone_column(self):
        largo = {"controles_esticados": [{"elemento": "input", "largura": 760}]}
        achou = navegador.cruzar([medida(390, 844), medida(820, 1180, **largo)])
        self.assertEqual([(a["id"], a["tamanhos"]) for a in achou], [("tablet-como-celular", [TABLET])])
        duas = medida(820, 1180, assinatura={"colunas": 2, "navegacao": "lateral"})
        self.assertEqual(navegador.cruzar([medida(390, 844), duas]), [])

    def test_same_composition_everywhere_except_for_reading(self):
        tamanhos = ((390, 844), (820, 1180), (1440, 900))
        self.assertIn("mesma-composicao", ids(navegador.cruzar([medida(w, h, linhas_de_dados=12) for w, h in tamanhos])))
        self.assertEqual(navegador.cruzar([medida(w, h, palavras_de_leitura=900, faixa_de_conteudo=[w // 2 - 150, w // 2 + 150])
                                           for w, h in tamanhos]), [])

    def test_break_between_the_chosen_sizes(self):
        quebra = {"rolagem_horizontal": [{"elemento": "section", "largura": 1120}]}
        achou = navegador.cruzar([medida(390, 844), medida(1440, 900)],
                                 [medida(704, 844), medida(768, 844, **quebra), medida(1088, 844, **quebra)])
        self.assertEqual([(a["id"], a["alvo"], a["tamanhos"]) for a in achou],
                         [("quebra-intermediaria", "section", ["768–1088 px"])])

    def test_column_hidden_on_the_phone_is_lost_information(self):
        def tabela(visiveis):
            return {"tabelas": [{"elemento": "table", "visivel": True, "colunas": [
                {"rotulo": r, "visivel": v} for r, v in zip(("Cliente", "Valor", "Prazo"), visiveis)]}]}
        achou = navegador.cruzar([medida(390, 844, **tabela((True, False, False))), medida(1440, 900, **tabela((True,) * 3))])
        self.assertEqual([(a["id"], a["detalhe"]) for a in achou], [("informacao-perdida", "colunas ocultas: Valor, Prazo")])

    def test_one_line_per_cause_with_defects_first(self):
        defeito = {"alvos_pequenos": [{"elemento": "a.x", "largura": 16, "altura": 16}],
                   "caixas_vazias": [{"elemento": "div.c", "largura": 400, "altura": 420, "preenchimento": 0.02}]}
        grupos = navegador.agrupar([medida(390, 844, **defeito), medida(430, 932, **defeito)])
        self.assertEqual([(g["id"], g["tamanhos"]) for g in grupos],
                         [("alvo-pequeno", ["390x844", "430x932"]), ("caixa-pouco-preenchida", ["390x844", "430x932"])])
        self.assertEqual(grupos[0]["natureza"], navegador.DEFEITO)


class GeometryTests(unittest.TestCase):
    """Pages rendered at six sizes, from a small phone to a wide monitor."""

    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        nomes = sorted(p.name for p in CASOS.glob("*.html"))
        r = cli("navegador", *(CASOS / n for n in nomes), "--saida", Path(cls.tmp.name) / "a", "--tamanhos", "essencial",
                "--capturas", "nenhuma", "--json", timeout=300)
        if r.returncode == 1:
            cls.tmp.cleanup()
            raise unittest.SkipTest("no local browser could be started: geometry on rendered pages stays pending")
        assert r.returncode == 0, r.stdout + r.stderr
        cls.paginas = dict(zip(nomes, json.loads(r.stdout)["paginas"]))

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def onde(self, caso):
        """{finding id: sizes where it appeared} for one page."""
        return {g["id"]: g["tamanhos"] for g in self.paginas[caso + ".html"]["adaptacao"]["achados"]}

    def test_app_too_narrow_on_a_large_monitor(self):
        onde = self.onde("estreito")
        self.assertEqual(onde["largura-ociosa"], ["1440x900", MONITOR])

    def test_dashboard_with_large_empty_boxes(self):
        self.assertIn(MONITOR, self.onde("vazios")["caixa-pouco-preenchida"])

    def test_tablet_treated_as_a_bigger_phone(self):
        onde = self.onde("tablet")
        self.assertEqual(onde["tablet-como-celular"], [TABLET, "1024x768"])
        self.assertIn(TABLET, onde["controle-esticado"])

    def test_phone_layout_with_oversized_parts(self):
        onde = self.onde("celular-grande")
        self.assertEqual(onde["componente-grande"], ["320x568", CELULAR])
        self.assertIn(CELULAR, onde["barras-altas"])
        self.assertIn("320x568", onde["conteudo-empurrado"])

    def test_dialog_partly_outside_the_phone(self):
        self.assertEqual(self.onde("modal")["fora-da-tela"], ["320x568", CELULAR])

    def test_menu_over_content_on_the_tablet_only(self):
        self.assertEqual(self.onde("menu")["encoberto"], [TABLET, "1024x768"])

    def test_table_that_drops_columns_on_the_phone(self):
        self.assertEqual(self.onde("tabela")["informacao-perdida"], ["320x568", CELULAR])
        self.assertIn("Valor", json.dumps(self.paginas["tabela.html"]["adaptacao"]["achados"], ensure_ascii=False))

    def test_intentional_negative_space_is_not_reported(self):
        self.assertEqual(self.onde("leitura"), {})

    def test_composition_designed_per_device_is_not_reported(self):
        self.assertEqual(self.onde("bom"), {})
        assinaturas = self.paginas["bom.html"]["adaptacao"]["assinaturas"]
        self.assertGreater(len({json.dumps(a, sort_keys=True) for a in assinaturas.values()}), 1)

    def test_no_capture_unless_asked(self):
        self.assertFalse(list(Path(self.tmp.name).rglob("*.png")))
        self.assertTrue((Path(self.tmp.name) / "a" / "observacoes.json").is_file())


class BehaviourTests(unittest.TestCase):
    """What the default sizes and the first state do not show."""

    def rodar(self, *args):
        r = cli("navegador", *args, timeout=180)
        if r.returncode == 1:
            self.skipTest("no local browser could be started: behaviour checks stay pending")
        return r

    def test_break_only_at_intermediate_widths(self):
        with tempfile.TemporaryDirectory() as tmp:
            base = (CASOS / "intermediaria.html", "--saida", Path(tmp) / "o", "--tamanhos", "390x844,1440x900",
                    "--capturas", "nenhuma", "--json")
            sem = json.loads(self.rodar(*base).stdout)["paginas"][0]["adaptacao"]
            com = json.loads(self.rodar(*base, "--varrer").stdout)["paginas"][0]["adaptacao"]
        self.assertNotIn("quebra-intermediaria", {g["id"] for g in sem["achados"]})
        quebra = [g for g in com["achados"] if g["id"] == "quebra-intermediaria"]
        self.assertEqual(len(quebra), 1)
        self.assertIn("rolagem-horizontal", json.dumps(quebra, ensure_ascii=False))
        self.assertGreater(com["larguras_varridas"], 10)

    def test_form_is_inspected_after_the_error_and_after_the_fix(self):
        with tempfile.TemporaryDirectory() as tmp:
            passos = [{"observar": "inicial"}, {"clicar": "#enviar"}, {"observar": "com erro", "capturar": ".campo"},
                      {"preencher": "#n", "texto": "Aurora Tanaka"}, {"preencher": "#m", "texto": "aurora@exemplo.test"},
                      {"tecla": "Enter"}, {"observar": "corrigido"}]
            gravar(Path(tmp) / "r.json", passos)
            r = self.rodar(CASOS / "formulario.html", "--saida", Path(tmp) / "o", "--tamanhos", CELULAR,
                           "--roteiro", Path(tmp) / "r.json", "--json")
            self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
            inicial, erro, corrigido = json.loads(r.stdout)["roteiro"]
            self.assertTrue((Path(tmp) / "o" / erro["captura"]).is_file())
        self.assertEqual((inicial["estado"]["invalidos"], inicial["novos"]), (0, []))
        self.assertEqual(erro["estado"]["invalidos"], 2)
        self.assertEqual(len(erro["estado"]["avisos"]), 2)
        self.assertTrue(any(n.startswith("sobreposicao") for n in erro["novos"]), erro["novos"])
        self.assertEqual((corrigido["estado"]["invalidos"], corrigido["achados"]), (0, []))

    def test_route_errors_are_usage_errors(self):
        with tempfile.TemporaryDirectory() as tmp:
            for passos, trecho in (([{"apertar": "#x"}], "ação desconhecida"), ([{"clicar": "#nao-existe"}], "nada corresponde")):
                gravar(Path(tmp) / "r.json", passos)
                r = self.rodar(CASOS / "formulario.html", "--saida", Path(tmp) / "o", "--roteiro", Path(tmp) / "r.json")
                self.assertEqual(r.returncode, 2, r.stdout + r.stderr)
                self.assertIn(trecho, r.stdout + r.stderr)


if __name__ == "__main__":
    unittest.main()
