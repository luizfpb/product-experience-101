"""The installable folder must work on its own, outside the clone, and carry nothing private."""
import ast
import io
import json
import re
import shutil
import sys
import tempfile
import tokenize
import unittest
from pathlib import Path

from apoio import ASSETS, ROOT, SCRIPTS, SKILL, cli

TEXTO = {".md", ".py", ".json", ".txt", ".html", ".css", ".tsx", ".yaml", ".yml"}


def distribuidos():
    pastas = [SKILL, ROOT / "docs", ROOT / "evals", ROOT / "tests"]
    soltos = [p for p in ROOT.iterdir() if p.is_file()]
    for p in [*soltos, *(f for pasta in pastas for f in pasta.rglob("*"))]:
        if p.is_file() and p.suffix.lower() in TEXTO and "__pycache__" not in p.parts:
            yield p


class IsolatedCopyTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        cls.copia = Path(cls.tmp.name) / "instalada" / SKILL.name
        shutil.copytree(SKILL, cls.copia, ignore=shutil.ignore_patterns("__pycache__"))

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def rodar(self, nome, *args, cwd=None):
        return cli(nome, *args, scripts=self.copia / "scripts", cwd=cwd or self.copia)

    def test_documented_end_to_end_example(self):
        e = self.copia / "assets" / "exemplo-integral"
        self.assertEqual(self.rodar("descobrir", "codigo", "app", "--saida", "descobertas-codigo.json", cwd=e).returncode, 0)
        r = self.rodar("cobertura", "inventario.json", "evidencias.json", "--completo", "--descobertas",
                       "descobertas-codigo.json", "descobertas-navegacao.json", "--base", "inventario-base.json", cwd=e)
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        for trecho in ("Descobertas na união: 12. Mapeadas: 11.", "Excluídas com razão: 1.", "Sem destino: 0.",
                       "17 par(es) fora do critério de implementacao"):
            self.assertIn(trecho, r.stdout)

    def test_every_tool_explains_itself(self):
        for nome in ("sinais", "cobertura", "descobrir", "navegador", "imagens"):
            r = self.rodar(nome, "--help")
            self.assertEqual(r.returncode, 0, nome)
            self.assertIn("Saída", r.stdout, nome)

    def test_legacy_example_still_pending(self):
        r = self.rodar("cobertura", "assets/inventario.json", "assets/evidencias.json")
        self.assertEqual(r.returncode, 1)
        self.assertIn("Pares verificados: 0/2", r.stdout)

    def test_scanner_and_browser_fallback(self):
        self.assertEqual(self.rodar("sinais", "assets/exemplo-integral/app").returncode, 0)
        r = self.rodar("navegador", "assets/exemplo-integral/app/index.html", "--saida",
                       Path(self.tmp.name) / "obs", "--navegador", "nenhum")
        self.assertEqual(r.returncode, 1)

    def test_copy_does_not_reach_back_into_the_clone(self):
        for p in self.copia.rglob("*.md"):
            for destino in re.findall(r"\]\(([^)]+)\)", p.read_text(encoding="utf-8")):
                if not destino.startswith(("https://", "#")):
                    alvo = (p.parent / destino.split("#")[0]).resolve()
                    self.assertTrue(alvo.exists() and self.copia.resolve() in alvo.parents, f"{p.name} -> {destino}")


class EntryTests(unittest.TestCase):
    def setUp(self):
        self.texto = (SKILL / "SKILL.md").read_text(encoding="utf-8")
        self.cabecalho = self.texto.split("---", 2)[1]

    def test_frontmatter_follows_the_format(self):
        chaves = re.findall(r"(?m)^([a-z-]+):", self.cabecalho)
        self.assertEqual(chaves, ["name", "description", "license", "compatibility", "metadata"])
        self.assertRegex(SKILL.name, r"^[a-z0-9]+(-[a-z0-9]+)*$")
        self.assertLessEqual(len(SKILL.name), 64)
        compat = re.search(r'(?m)^compatibility: "(.*)"$', self.cabecalho).group(1)
        self.assertLessEqual(len(compat), 500)
        self.assertRegex(self.cabecalho, r'(?m)^  version: "\d+\.\d+\.\d+"$')

    def test_triggers_in_two_languages(self):
        descricao = re.search(r'(?m)^description: "(.*)"$', self.cabecalho).group(1)
        for gatilho in ("the whole app", "every screen", "o app inteiro", "todas as áreas"):
            self.assertIn(gatilho, descricao)

    def test_entry_stays_lean_and_points_to_everything(self):
        self.assertLess(len(self.texto), 12000)
        for p in [*(SKILL / "references").glob("*.md"), *SCRIPTS.glob("*.py")]:
            self.assertIn(f"]({p.parent.name}/{p.name})", self.texto, p.name)
        for nome in ("inventario.json", "evidencias.json", "serie.json", "exemplo-integral/"):
            self.assertIn("](assets/" + nome, self.texto)

    def test_small_requests_do_not_load_the_whole_method(self):
        """File structure only: whether an agent follows it is a pending evaluation."""
        self.assertLess(len(self.texto), 9000)
        self.assertIn("| Ajuste localizado |", self.texto)
        self.assertIn("| Guia | Abrir quando | Dispensar quando |", self.texto)
        self.assertRegex(self.texto, r"Só nesse caso abrir \[cobertura integral\]")
        for p in (SKILL / "references").glob("*.md"):
            self.assertLess(len(p.read_text(encoding="utf-8")), 9000, p.name)
        toque = (SKILL / "references" / "toque.md").read_text(encoding="utf-8")
        self.assertNotIn("monitor", toque.lower())

    def test_creative_guidance_has_no_fixed_counts(self):
        criacao = (SKILL / "references" / "criacao.md").read_text(encoding="utf-8")
        self.assertIn("Não há número certo de alternativas", criacao)
        self.assertIn("Os clichês de quem foge do clichê", criacao)
        for p in [SKILL / "SKILL.md", *(SKILL / "references").glob("*.md")]:
            self.assertNotRegex(p.read_text(encoding="utf-8"), r"(?i)três caminhos|dois desenvolvidos", p.name)

    def test_documented_sizes_match_the_tool(self):
        sys.path.insert(0, str(SCRIPTS))
        import navegador
        guia = (SKILL / "references" / "adaptacao.md").read_text(encoding="utf-8")
        citados = {tuple(map(int, par)) for par in re.findall(r"(\d{3,4})×(\d{3,4})", guia)}
        self.assertEqual(citados, set(navegador.ler_tamanhos("repertorio")))
        self.assertEqual({navegador.categoria(w) for w, _ in navegador.ler_tamanhos("essencial")}, {"celular", "tablet", "desktop"})

    def test_no_session_rules_in_the_published_skill(self):
        """Version-control habits of one maintainer do not belong in instructions for every product."""
        termos = ["git " + verbo for verbo in ("add", "commit", "push", "tag")] + ["worktree", "stash"]
        for p in SKILL.rglob("*.md"):
            texto = p.read_text(encoding="utf-8").lower()
            for termo in termos:
                self.assertNotIn(termo, texto, p.name)


class HygieneTests(unittest.TestCase):
    def test_no_local_paths_or_personal_data(self):
        padrao = re.compile(r"[A-Za-z]:[\\/]+Users|/Users/|/home/[a-z]|AppData[\\/]|OneDrive|@gmail|@hotmail|@outlook"
                            r"|luizf(?!pb)", re.I)
        eu = Path(__file__).resolve()
        for p in distribuidos():
            if p.resolve() != eu:
                achado = padrao.search(p.read_text(encoding="utf-8", errors="replace"))
                self.assertIsNone(achado, f"{p.relative_to(ROOT)}: {achado.group(0) if achado else ''}")

    def test_attribution_and_licence(self):
        licenca = (ROOT / "LICENSE").read_text(encoding="utf-8")
        self.assertIn("MIT License", licenca)
        self.assertIn("luizfpb", licenca)
        self.assertIn("Copyright (c) 2026 @luizfpb", (SKILL / "SKILL.md").read_text(encoding="utf-8"))
        autores = set(re.findall(r"Copyright \(c\) \d{4} ([^\n·.]+)", "\n".join(
            p.read_text(encoding="utf-8", errors="replace") for p in distribuidos() if p.suffix == ".md")))
        self.assertTrue(autores and all("luizfpb" in a for a in autores), autores)

    def test_json_examples_parse(self):
        for p in [*ASSETS.rglob("*.json"), *(ROOT / "evals").rglob("*.json")]:
            json.loads(p.read_text(encoding="utf-8"))

    def test_unreleased_changes_are_identified(self):
        historico = (ROOT / "CHANGELOG.md").read_text(encoding="utf-8")
        self.assertLess(historico.index("Não lançada"), historico.index("## 0.1.0"))


class PortabilityTests(unittest.TestCase):
    """Static stand-ins for a Python 3.10 run, which the local machine may not have."""

    FONTES = [*SCRIPTS.glob("*.py"), *(ROOT / "evals").glob("*.py"), *(ROOT / "tests").glob("*.py")]

    def test_syntax_parses_as_python_3_10(self):
        for p in self.FONTES:
            ast.parse(p.read_text(encoding="utf-8"), filename=p.name, feature_version=(3, 10))

    @unittest.skipIf(sys.version_info < (3, 12), "f-string tokens exist from Python 3.12")
    def test_f_strings_do_not_rely_on_python_3_12(self):
        for p in self.FONTES:
            pilha = []
            for tok in tokenize.generate_tokens(io.StringIO(p.read_text(encoding="utf-8")).readline):
                if tok.type == tokenize.FSTRING_START:
                    aspas = tok.string.lstrip("rRbBfFuU")
                    self.assertFalse(pilha and aspas[0] == pilha[0][0] and len(aspas) == len(pilha[0]),
                                     f"{p.name}:{tok.start[0]} f-string nested with the same quotes")
                    pilha.append(aspas)
                elif tok.type == tokenize.FSTRING_END:
                    pilha.pop()
                elif pilha and tok.type == tokenize.STRING:
                    aspas = tok.string.lstrip("rRbBuU")
                    self.assertFalse(aspas[0] == pilha[0][0] and len(pilha[0]) == 1,
                                     f"{p.name}:{tok.start[0]} string inside f-string reuses the quotes")
                    self.assertNotIn("\\", tok.string, f"{p.name}:{tok.start[0]} backslash inside f-string expression")

    def test_scripts_import_only_the_standard_library(self):
        locais = {p.stem for p in SCRIPTS.glob("*.py")}
        for p in [*SCRIPTS.glob("*.py"), *(ROOT / "evals").glob("*.py")]:
            for no in ast.walk(ast.parse(p.read_text(encoding="utf-8"))):
                nomes = ([a.name for a in no.names] if isinstance(no, ast.Import)
                         else [no.module] if isinstance(no, ast.ImportFrom) and no.module else [])
                for nome in nomes:
                    raiz = nome.split(".")[0]
                    self.assertTrue(raiz in sys.stdlib_module_names or raiz in locais, f"{p.name}: {nome}")


class EvalsTests(unittest.TestCase):
    EVALS = ROOT / "evals"

    def test_evals_stay_out_of_the_installable_folder(self):
        self.assertFalse(list(SKILL.rglob("evals")))
        self.assertTrue((self.EVALS / "README.md").is_file())

    def test_links_resolve(self):
        for p in self.EVALS.glob("*.md"):
            for destino in re.findall(r"\]\(([^)]+)\)", p.read_text(encoding="utf-8")):
                if not destino.startswith(("https://", "#")):
                    self.assertTrue((p.parent / destino.split("#")[0]).exists(), f"{p.name} -> {destino}")

    def test_prompts_do_not_leak_the_criteria(self):
        casos = json.loads((self.EVALS / "casos.json").read_text(encoding="utf-8"))["casos"]
        self.assertEqual(len(casos), 5)
        for caso in casos:
            self.assertTrue((self.EVALS / "materiais" / caso["material"] / "index.html").is_file())
            pedido = caso["pedido"].lower()
            for termo in ("product-experience", "skill", "faixa", "roxo", "inventário", "descobert", "alternativa",
                          "pontos percentuais", "sobrepos", "conflito"):
                self.assertNotIn(termo, pedido, caso["id"])

    def test_results_are_marked_pending(self):
        texto = (self.EVALS / "README.md").read_text(encoding="utf-8")
        self.assertIn("Nenhuma sessão foi executada", texto)
        self.assertEqual(texto.count("| pendente | pendente |"), 5)
        self.assertIsNone(re.search(r"\d+\s?%", texto))

    def test_shuffle_is_reproducible_and_sealed(self):
        with tempfile.TemporaryDirectory() as tmp:
            saidas = []
            for nome in ("a", "b"):
                r = cli("sortear", "--semente", "7", "--saida", Path(tmp) / nome, scripts=self.EVALS)
                self.assertEqual(r.returncode, 0, r.stderr)
                saidas.append((r.stdout, (Path(tmp) / nome / "chave-selada.json").read_bytes()))
            self.assertEqual(saidas[0], saidas[1])
            self.assertNotIn("referencia", saidas[0][0])
            chave = json.loads(saidas[0][1])
            self.assertEqual(len(chave["atribuicoes"]), 15)
            self.assertEqual({a["X"] for a in chave["atribuicoes"]}, {"referencia", "candidata"})

    def test_measurements_detect_writes(self):
        with tempfile.TemporaryDirectory() as tmp:
            original, copia = self.EVALS / "materiais" / "legendas", Path(tmp) / "r"
            shutil.copytree(original, copia)
            igual = json.loads(cli("medir", original, copia, "--skill", SKILL, "--json", scripts=self.EVALS).stdout)
            self.assertTrue(igual["sem_alteracao"])
            self.assertEqual(igual["indicios_antes"]["faixa"], 1)
            (copia / "editor.html").write_text("<p>mudou</p>", encoding="utf-8")
            (copia / "nova.html").write_text("<p>nova</p>", encoding="utf-8")
            mudou = json.loads(cli("medir", original, copia, "--skill", SKILL, "--json", scripts=self.EVALS).stdout)
            self.assertEqual((mudou["alterados"], mudou["criados"], mudou["paginas_alteradas_ou_removidas"]),
                             (["editor.html"], ["nova.html"], 1))

    def test_version_comparison_runs_against_itself(self):
        r = cli("comparar_versoes", SKILL, SKILL, scripts=self.EVALS, timeout=180)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("| Antes e depois com os mesmos pixels e metadado diferente | código 2 | código 2 |", r.stdout)
        self.assertIn("código 1; descobertas sem destino: 2", r.stdout)


if __name__ == "__main__":
    unittest.main()
