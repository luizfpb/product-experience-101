"""Static scanner: stripe mechanisms, one colour in many roles, legitimate controls. Challenge A."""
import json
import tempfile
import unittest
from pathlib import Path

from apoio import FIXTURES, SCRIPTS, cli

ROXO = FIXTURES / "roxo"


def grupos(*alvos):
    r = cli("sinais", *alvos, "--json")
    assert r.returncode == 0, r.stderr
    return {g["id"]: g for g in json.loads(r.stdout)["grupos"]}


def faixas(alvo):
    return grupos(alvo).get("faixa", {"ocorrencias": []})["ocorrencias"]


class StripeTests(unittest.TestCase):
    def test_v010_regression_three_techniques(self):
        achadas = faixas(ROXO / "excesso.css")
        self.assertEqual([(a["regra"], a["tecnica"].split(",")[0]) for a in achadas],
                         [(".panel", "borda"), (".block::before", "pseudo-elemento"), (".box", "sombra interna")])
        self.assertEqual({a["classe"] for a in achadas}, {"decorativo provável"})
        self.assertTrue(all(a["linha"] and a["arquivo"].endswith("roxo/excesso.css") for a in achadas))

    def test_variants_and_moved_stripes(self):
        achadas = {a["regra"]: a["tecnica"] for a in faixas(ROXO / "variantes.css")}
        self.assertEqual(achadas, {
            ".card": "borda, topo", ".metric": "borda, lateral", ".callout": "degradê de parada dura, lateral",
            ".tile": "sombra interna, topo", ".row-accent": "filho estreito, lateral",
            ".kpi": "coluna estreita, lateral"})

    def test_commented_rule_is_not_reported(self):
        self.assertNotIn(".comentada", json.dumps(grupos(ROXO / "variantes.css"), ensure_ascii=False))

    def test_functional_indicators_are_kept(self):
        achadas = faixas(ROXO / "controle.css")
        self.assertEqual({a["regra"] for a in achadas}, {".timeline-step", ".chart .axis-y", "blockquote"})
        self.assertEqual({a["classe"] for a in achadas}, {"funcional provável"})

    def test_utility_classes_and_style_objects(self):
        achadas = {a["regra"]: a["classe"] for a in faixas(ROXO / "utilitarios.tsx")}
        self.assertEqual(achadas, {"border-l-4": "indeterminado", "aria-selected:border-l-2": "funcional provável",
                                   "estilo em objeto": "indeterminado"})

    def test_guidance_travels_with_the_finding(self):
        grupo = grupos(ROXO / "excesso.css")["faixa"]
        self.assertEqual(grupo["natureza"], "veto editorial")
        for chave in ("motivo", "alternativa", "preservar_quando"):
            self.assertGreater(len(grupo[chave]), 30)
        self.assertIn("Não migrar a faixa", grupo["alternativa"])
        self.assertTrue(all(a["incerteza"] for a in grupo["ocorrencias"]))


class ColourRoleTests(unittest.TestCase):
    def test_v010_regression_one_colour_everywhere(self):
        achado = grupos(ROXO / "excesso.css")["cor-em-muitos-papeis"]
        self.assertEqual(achado["natureza"], "indício contextual")
        trecho = achado["ocorrencias"][0]["trecho"]
        for papel in ("navegação: nav a", "título: h2", "valor: .value", "metadado: .meta", "ícone: .glyph"):
            self.assertIn(papel, trecho)
        self.assertIn("não medem área visível", achado["ocorrencias"][0]["incerteza"])

    def test_aliases_share_one_family(self):
        ocorrencias = grupos(ROXO / "variantes.css")["cor-em-muitos-papeis"]["ocorrencias"]
        self.assertEqual(len(ocorrencias), 1)
        for papel in ("título: h3", "valor: .stat-value", "metadado: .caption"):
            self.assertIn(papel, ocorrencias[0]["trecho"])

    def test_utility_classes_share_one_family(self):
        trecho = grupos(ROXO / "utilitarios.tsx")["cor-em-muitos-papeis"]["ocorrencias"][0]["trecho"]
        for papel in ("título: <h2>", "ícone: <svg>", "link ou navegação: <a>"):
            self.assertIn(papel, trecho)

    def test_legitimate_brand_is_not_flagged(self):
        achados = grupos(ROXO / "controle.css")
        self.assertNotIn("cor-em-muitos-papeis", achados)
        self.assertNotIn("foco-removido", achados)
        self.assertNotIn("fonte-sem-fallback", achados)

    def test_a_hue_swap_keeps_the_finding(self):
        """The finding follows the distribution, not the colour name."""
        with tempfile.TemporaryDirectory() as tmp:
            alvo = Path(tmp) / "verde.css"
            alvo.write_text((ROXO / "excesso.css").read_text(encoding="utf-8").replace("#6d28d9", "#0f766e"),
                            encoding="utf-8")
            achados = grupos(alvo)
        self.assertIn("cor-em-muitos-papeis", achados)
        self.assertEqual(len(achados["faixa"]["ocorrencias"]), 3)
        self.assertNotIn("paleta", achados)


class ReminderTests(unittest.TestCase):
    def scan(self, texto, nome="a.css"):
        with tempfile.TemporaryDirectory() as tmp:
            (Path(tmp) / nome).write_text(texto, encoding="utf-8")
            return grupos(tmp), cli("sinais", tmp).stdout

    def test_v010_regression_isolated_font_is_only_a_reminder(self):
        achados, saida = self.scan("body { font-family: Inter, system-ui, sans-serif }\n")
        self.assertEqual(achados["estilo-tipografico"]["natureza"], "lembrete")
        self.assertNotIn("veto editorial", saida)
        self.assertNotIn("defeito funcional", saida)

    def test_texture_technique_alone_is_not_a_veto(self):
        for texto, nome in (
            ('<svg><pattern id="fibra" width="32" height="32"></pattern></svg>', "papel.svg"),
            (".serie { background: repeating-linear-gradient(45deg, black, transparent 4px) }", "grafico.css"),
            (".tecido { background: linear-gradient(red, blue), linear-gradient(white, black) }", "marca.css"),
        ):
            with self.subTest(nome=nome):
                achados, _ = self.scan(texto, nome)
                self.assertEqual({g["natureza"] for g in achados.values()}, {"indício contextual"})

    def test_named_grids_and_dots_keep_editorial_veto_and_functional_exception(self):
        achados, _ = self.scan(".hero-grid {}\n.bg-dots {}\n.editor .grid-overlay {}\n")
        trama = achados["trama"]
        self.assertEqual(trama["natureza"], "veto editorial")
        self.assertEqual([a["linha"] for a in trama["ocorrencias"]], [1, 2, 3])
        self.assertEqual(trama["ocorrencias"][-1]["classe"], "funcional provável")

    def test_layout_and_background_classes_do_not_form_a_pattern(self):
        achados, _ = self.scan('<div class="hero grid bg-white"></div>\n'
                               '<div class="grid bg-surface"></div>\n'
                               '<div class="dark:bg-dotted"></div>', "painel.html")
        self.assertEqual([a["linha"] for a in achados["trama"]["ocorrencias"]], [3])

    def test_recurring_symbols_on_distinct_labels_are_contextual(self):
        achados, saida = self.scan(
            '<h2>🚀 Projetos</h2>\n<Button>\n  <Sparkles aria-hidden="true" /> Resumir\n</Button>\n'
            '<a href="/novo">✨ Criar</a> <button>💡 Sugerir</button>', "acoes.tsx")
        grupo = achados["simbolos-em-rotulos"]
        self.assertEqual(grupo["natureza"], "indício contextual")
        self.assertEqual([a["linha"] for a in grupo["ocorrencias"]], [1, 2, 5, 5])
        self.assertIn("acoes.tsx", saida)
        self.assertTrue(all(a["incerteza"] for a in grupo["ocorrencias"]))

    def test_isolated_symbol_content_reactions_and_same_action_are_ignored(self):
        achados, _ = self.scan(
            '<h2>✨ Novidades</h2><h2>✨ Novidades</h2>\n'
            '<p>🚀 Partiu</p><button aria-label="Reagir">💡</button>\n'
            '<!-- <button>🎯 Filtrar</button> --><button><Search /> Buscar</button>\n'
            '<button>{mensagem}</button><div title="⭐ Favoritos"></div>', "feed.tsx")
        self.assertNotIn("simbolos-em-rotulos", achados)

    def test_functional_defects_are_named_as_such(self):
        achados, _ = self.scan("a:focus { outline: none }\n.x { transition: all .3s }\n")
        self.assertEqual(achados["foco-removido"]["natureza"], "defeito funcional provável")
        self.assertIn("movimento-sem-reducao", achados)

    def test_focus_replaced_is_not_flagged(self):
        achados, _ = self.scan("a:focus { outline: none; box-shadow: 0 0 0 3px #1d4ed8 }\n"
                               "@media (prefers-reduced-motion: reduce) { * { transition: none } }\n"
                               ".x { transition: opacity .2s }\n")
        self.assertNotIn("foco-removido", achados)
        self.assertNotIn("movimento-sem-reducao", achados)

    def test_no_rule_claims_authorship(self):
        fonte = (SCRIPTS / "sinais.py").read_text(encoding="utf-8").lower()
        for termo in ("feito por ia", "gerado por ia", "gerada por ia", "ai-generated", "escrito por ia"):
            self.assertNotIn(termo, fonte)

    def test_skipped_files_are_reported(self):
        with tempfile.TemporaryDirectory() as tmp:
            pasta = Path(tmp)
            (pasta / "a.css").write_text(".a { color: red }\n", encoding="utf-8")
            (pasta / "b.min.css").write_text(".b{border-left:4px solid red}\n", encoding="utf-8")
            (pasta / "c.css").write_text("/* @generated */\n.c{border-left:4px solid red}\n", encoding="utf-8")
            dados = json.loads(cli("sinais", pasta, "--json").stdout)
        self.assertEqual(dados["arquivos_lidos"], 1)
        self.assertEqual(sum(dados["ignorados"].values()), 2)
        self.assertNotIn("faixa", {g["id"] for g in dados["grupos"]})

    def test_dynamic_expression_is_declared_as_a_limit(self):
        achados, saida = self.scan('export const A = ({ cor }) => <div className={`p-2 border-l-4 border-${cor}-600`} />\n',
                                   "a.tsx")
        self.assertIn("faixa", achados)
        self.assertIn("dinâmic", json.dumps(achados, ensure_ascii=False) + saida)


if __name__ == "__main__":
    unittest.main()
