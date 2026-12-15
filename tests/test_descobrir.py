"""Discovery collector: reproducible candidates from code, portable manual entry, inventory drafts."""
import json
import os
import shutil
import tempfile
import unittest
from pathlib import Path

from apoio import EXEMPLO, cli


def chaves(dados):
    return {i["chave"]: i for i in dados["itens"]}


class Pasta(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.pasta = Path(tmp.name)

    def arquivo(self, rel, texto="export default function Page() { return <main /> }\n"):
        alvo = self.pasta / rel
        alvo.parent.mkdir(parents=True, exist_ok=True)
        alvo.write_text(texto, encoding="utf-8")
        return alvo

    def codigo(self, *pastas):
        r = cli("descobrir", "codigo", *(pastas or [self.pasta]))
        return r.returncode, (json.loads(r.stdout) if r.stdout.strip() else {})


class ExampleTests(Pasta):
    def test_shipped_discoveries_are_reproducible(self):
        shutil.copytree(EXEMPLO, self.pasta / "e")
        e = self.pasta / "e"
        self.assertEqual(cli("descobrir", "codigo", "app", "--saida", "c.json", cwd=e).returncode, 0)
        self.assertEqual(cli("descobrir", "manual", "notas-navegacao.txt", "--tipo", "navegacao", "--fonte",
                             "navegacao-observada", "--metodo", "Percurso manual pelo menu e pelas ações visíveis",
                             "--saida", "n.json", cwd=e).returncode, 0)
        self.assertEqual((e / "c.json").read_bytes(), (e / "descobertas-codigo.json").read_bytes())
        self.assertEqual((e / "n.json").read_bytes(), (e / "descobertas-navegacao.json").read_bytes())

    def test_static_pages(self):
        _, dados = self.codigo(EXEMPLO / "app")
        itens = chaves(dados)
        self.assertTrue(itens["pagina:/arquivo-morto.html"]["sem_ligacao_de_entrada"])
        self.assertNotIn("sem_ligacao_de_entrada", itens["pagina:/convites.html"])
        self.assertTrue(itens["pagina:/obra.html"]["dinamica"])
        for chave in ("aba:/equipe.html#convites", "dialogo:/equipe.html#pedir-permissao",
                      "saida:/obra.html#imprimir", "saida:/obras.html#baixar-acervo.csv"):
            self.assertIn(chave, itens)
        self.assertNotIn(str(EXEMPLO.parent), json.dumps(dados))
        self.assertIn("Não vê", dados["fonte"]["limites"])


class ConventionTests(Pasta):
    def test_folder_routes(self):
        for rel in ("app/(painel)/inicio/page.tsx", "app/equipe/[id]/page.tsx", "app/_lib/page.tsx",
                    "app/equipe/error.tsx", "app/api/exportar/route.ts", "app/@modal/(.)foto/page.tsx"):
            self.arquivo(rel)
        self.arquivo("app/equipe/page.tsx", "// <Dialog id='fantasma'>\nexport default function P() {\n"
                                            "  return <Dialog id=\"convidar\"><a href=\"/inicio\">x</a></Dialog>\n}\n")
        codigo, dados = self.codigo()
        itens = chaves(dados)
        self.assertEqual(codigo, 0)
        for chave in ("rota:/inicio", "rota:/equipe", "rota:/equipe/[id]", "estado:/equipe#erro",
                      "manipulador:/api/exportar"):
            self.assertIn(chave, itens)
        self.assertFalse([c for c in itens if "_lib" in c or "fantasma" in c or "(painel)" in c])
        dialogo = itens["dialogo:app/equipe/page.tsx"]  # the commented one on line 1 is not counted
        self.assertEqual((dialogo["localizador"], dialogo.get("ocorrencias", 1)), ("app/equipe/page.tsx:3", 1))
        self.assertTrue([c for c in itens if c.startswith("rota:/foto")])
        self.assertNotIn("sem_ligacao_de_entrada", itens["rota:/inicio"])

    def test_route_folder_given_as_the_root(self):
        self.arquivo("app/conta/exportar/page.tsx")
        _, dados = self.codigo(self.pasta / "app")
        self.assertIn("rota:/conta/exportar", chaves(dados))

    def test_declared_routes_and_screens(self):
        self.arquivo("src/rotas.tsx", '<Route path="/relatorios/:id" element={<R />} />\n'
                                      '<Stack.Screen name="Leitura" component={L} />\n')
        _, dados = self.codigo()
        itens = chaves(dados)
        self.assertIn("rota:/relatorios/:id", itens)
        self.assertTrue([c for c in itens if c.endswith("Leitura")])
        self.assertEqual(itens["rota:/relatorios/:id"]["precisao"], "heuristica")

    def test_generated_large_and_linked_files_are_skipped(self):
        self.arquivo("app/a/page.tsx")
        self.arquivo("app/b/page.tsx", "// @generated\nexport default 1\n")
        self.arquivo("app/c/page.tsx", "x" * (2 * 1024 * 1024 + 1))
        try:
            os.symlink(self.pasta / "app" / "a", self.pasta / "app" / "d", target_is_directory=True)
            ligado = True
        except (OSError, NotImplementedError):
            ligado = False
        _, dados = self.codigo()
        self.assertEqual(sorted(chaves(dados)), ["rota:/a"])
        ignorados = dados["resumo"]["ignorados"]
        self.assertEqual(ignorados.get("gerado ou minificado"), 1)
        self.assertEqual(ignorados.get("maior que 2 MiB"), 1)
        self.assertEqual(ignorados.get("link simbólico"), 1 if ligado else None)

    def test_nothing_found(self):
        self.arquivo("leia.txt", "nada")
        self.assertEqual(self.codigo()[0], 1)
        self.assertEqual(cli("descobrir", "codigo", self.pasta / "ausente").returncode, 2)


class ManualTests(Pasta):
    def manual(self, texto, *extra):
        notas = self.arquivo("notas.txt", texto)
        r = cli("descobrir", "manual", notas, "--tipo", "navegacao", "--fonte", "percurso", *extra)
        return r.returncode, (json.loads(r.stdout) if r.returncode == 0 else r.stderr)

    def test_portable_entry(self):
        codigo, dados = self.manual("# comentário\n\n/inicio | Menu > Início | Início | celular, desktop\n"
                                    "tela:Leitura | Aba inferior > Leitura\n", "--limites", "Só o perfil comum")
        self.assertEqual(codigo, 0)
        itens = chaves(dados)
        self.assertEqual(itens["rota:/inicio"]["dispositivos"], ["celular", "desktop"])
        self.assertEqual(itens["tela:Leitura"]["localizador"], "Aba inferior > Leitura")
        self.assertEqual((dados["fonte"]["tipo"], dados["fonte"]["limites"]), ("navegacao", "Só o perfil comum"))

    def test_bad_lines_are_refused(self):
        self.assertEqual(self.manual("/inicio\n")[0], 2)
        self.assertEqual(self.manual("/a | menu\n/a | outro\n")[0], 2)
        self.assertEqual(self.manual("# só comentário\n")[0], 1)


class DraftTests(Pasta):
    def test_draft_cannot_pass_as_an_inventory(self):
        shutil.copytree(EXEMPLO, self.pasta / "e")
        e = self.pasta / "e"
        r = cli("descobrir", "rascunho", "descobertas-codigo.json", "descobertas-navegacao.json",
                "--saida", "rascunho.json", cwd=e)
        self.assertEqual(r.returncode, 0, r.stderr)
        rascunho = json.loads((e / "rascunho.json").read_text(encoding="utf-8"))
        self.assertEqual(len(rascunho["superficies"]), 6)
        self.assertEqual(len(rascunho["pendencias"]), 6)
        r = cli("cobertura", "rascunho.json", "evidencias.json", cwd=e)
        self.assertEqual(r.returncode, 2)
        self.assertIn("campo inválido ou vazio", r.stderr)

    def test_draft_fills_what_can_be_derived_and_starts_the_record(self):
        shutil.copytree(EXEMPLO, self.pasta / "e")
        e = self.pasta / "e"
        r = cli("descobrir", "rascunho", "descobertas-codigo.json", "descobertas-navegacao.json", "--saida", "r.json",
                "--dispositivos", "celular,desktop", "--perfil", "Equipe de obra", "--evidencias", "ev.json", cwd=e)
        self.assertEqual(r.returncode, 0, r.stderr)
        rascunho = json.loads((e / "r.json").read_text(encoding="utf-8"))
        for tela in rascunho["superficies"]:
            self.assertEqual((tela["dispositivos"], tela["perfil"], tela["estado"]), (["celular", "desktop"], "Equipe de obra", "padrão"))
            self.assertNotIn(tela["entrada"], ("", "..."))
            self.assertEqual(tela["tarefa"], "...")
            tela["tarefa"] = "Conferir " + tela["tela"]
        self.assertEqual(len(json.loads((e / "ev.json").read_text(encoding="utf-8"))), 12)
        (e / "r.json").write_text(json.dumps(rascunho, ensure_ascii=False), encoding="utf-8")
        r = cli("cobertura", "r.json", "ev.json", cwd=e)
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertIn("restam 12 par(es)", r.stdout)
        self.assertEqual(sum(l.startswith("pendente ") for l in r.stdout.splitlines()), 1)

    def test_draft_only_adds_what_is_missing(self):
        shutil.copytree(EXEMPLO, self.pasta / "e")
        e = self.pasta / "e"
        r = cli("descobrir", "rascunho", "descobertas-codigo.json", "descobertas-navegacao.json",
                "--inventario", "inventario.json", cwd=e)
        dados = json.loads(r.stdout)
        novos = [s for s in dados["superficies"] if s["entrada"] == "..."]
        self.assertEqual(novos, [])
        self.assertEqual(len(dados["superficies"]), 11)


if __name__ == "__main__":
    unittest.main()
