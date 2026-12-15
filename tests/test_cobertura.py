"""Integral coverage: reconciliation with independent discoveries and per-surface decisions."""
import json
import shutil
import tempfile
import unittest

from apoio import Caso, cli, gravar, png


class Base(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.caso = Caso(tmp.name)

    def espera(self, codigo, *trechos, **opcoes):
        r = self.caso.rodar(**opcoes)
        self.assertEqual(r.returncode, codigo, r.stdout + r.stderr)
        for trecho in trechos:
            self.assertIn(trecho, r.stdout + r.stderr)
        self.assertNotIn("100%", r.stdout)
        return r


class ReconciliationTests(Base):
    """Challenge B: an app with a page outside the menu, a tab without URL, a permission dialog,
    a dynamic route, an export, a blocked state and a function merged into another screen."""

    def test_valid_end_to_end(self):
        r = self.espera(0, "Sem destino: 0", "Excluídas com razão: 1", "Pares verificados: 17/17",
                        "Implementação: registros consistentes", "não medem qualidade")
        self.assertIn("5 tela(s), 5 variante(s), 1 jornada(s)", r.stdout)
        self.assertIn("Revisão por par: alterados 14, integrados 1, mantidos 2.", r.stdout)

    def test_json_report(self):
        dados = json.loads(self.caso.rodar("--json").stdout)
        self.assertEqual((dados["codigo"], dados["modo"]), (0, "implementacao"))
        self.assertEqual(dados["conciliacao"]["total"], 12)
        self.assertEqual(dados["conciliacao"]["familias"], ["estrutura", "navegacao"])

    def test_removed_discovery_is_flagged(self):
        self.caso.remover("equipe-convites")
        self.espera(1, "Sem destino: aba:/equipe.html#convites", "ID apagado desde a linha de base: equipe-convites")

    def test_removed_device_is_flagged(self):
        self.caso.remover("obra", "celular")
        self.espera(1, "dispositivo perdido sem justificativa: obra/celular", "obra: descoberta em celular sem par")

    def test_device_dropped_with_reason(self):
        self.caso.remover("obra", "celular")
        self.caso.superficie("obra")["inaplicaveis"] = [
            {"dispositivo": "celular", "motivo": "A ficha completa foi movida para a lista no celular"}]
        self.espera(0)

    def test_page_outside_the_menu_needs_a_destiny(self):
        self.caso.inv["exclusoes"] = []
        self.espera(1, "Sem destino: pagina:/arquivo-morto.html")
        self.caso.inv["pendencias"] = [{"chave": "pagina:/arquivo-morto.html", "motivo": "aguarda decisão"}]
        self.espera(1, "1 descoberta(s) pendente(s)")

    def test_exclusion_must_be_demonstrated(self):
        self.caso.inv["exclusoes"][0]["prova"] = "não usada"
        self.espera(1, "exclusão de pagina:/arquivo-morto.html", "Demonstrar por que não é uma superfície")

    def test_state_found_only_by_navigation(self):
        self.caso.remover("equipe-acesso-negado")
        self.espera(1, "Sem destino: estado:/equipe.html#acesso-negado")

    def test_dynamic_route_needs_covered_entries(self):
        del self.caso.superficie("obra")["entradas_cobertas"]
        self.espera(1, "obra: modelo dinâmico pagina:/obra.html sem entradas_cobertas")

    def test_integrated_function_keeps_every_action(self):
        del self.caso.par("convites-antigos")["acoes_destino"]["Cancelar convite"]
        self.espera(1, "Completar convites-antigos/desktop - ações sem destino no novo fluxo: Cancelar convite")

    def test_action_dropped_since_the_baseline(self):
        self.caso.superficie("convites-antigos")["acoes"].remove("Cancelar convite")
        del self.caso.par("convites-antigos")["acoes_destino"]["Cancelar convite"]
        self.espera(1, "ação sem destino: convites-antigos · Cancelar convite")
        self.caso.superficie("convites-antigos")["acoes_removidas"] = [
            {"acao": "Cancelar convite", "motivo": "Convites agora expiram sozinhos em sete dias"}]
        self.espera(0)

    def test_audit_row_without_dependencies_is_stale(self):
        del self.caso.par("obras", "celular")["dependencias"]
        self.espera(1, "Evidência vencida obras/celular - sem revisão anotada em dependencias: estilo-global")

    def test_blocked_stays_in_the_count(self):
        row = self.caso.par("equipe-acesso-negado")
        row.clear()
        row.update(id="equipe-acesso-negado", dispositivo="desktop", status="bloqueada",
                   motivo="Sem conta de leitura no ambiente de teste")
        self.espera(1, "bloqueados 1", "Pares verificados: 16/17", "1 par(es) fora do critério de implementacao")

    def test_scope_uncertainty_blocks_completion(self):
        self.caso.inv["incertezas"] = [{"area": "aplicativo de celular", "motivo": "sem acesso ao código nativo"}]
        self.espera(1, "incerteza de escopo: aplicativo de celular")

    def test_open_regression_blocks_completion(self):
        self.caso.inv["regressoes"] = [{"descricao": "Exportar CSV perdeu a coluna de autoria", "situacao": "aberta"}]
        self.espera(1, "1 regressão(ões) aberta(s)")
        self.caso.inv["regressoes"][0]["situacao"] = "corrigida"
        self.espera(0)

    def test_surface_without_origin(self):
        self.caso.superficie("obras")["descobertas"] = []
        self.espera(1, "obras: superfície sem origem rastreável", "Sem destino: pagina:/obras.html")


class IndependenceTests(Base):
    def test_strict_mode_needs_discoveries_and_baseline(self):
        self.espera(1, "sem --descobertas", fontes=())
        self.espera(1, "sem --base", base=None)

    def test_one_family_is_not_enough(self):
        self.espera(1, "falta fonte independente", fontes=("descobertas-codigo.json",))

    def test_inventory_is_not_a_source(self):
        shutil.copy(self.caso.pasta / "inventario.json", self.caso.pasta / "navegacao.json")
        self.espera(2, "Um inventário não serve como fonte", fontes=("descobertas-codigo.json", "navegacao.json"))

    def test_renamed_copy_is_not_a_second_source(self):
        copia = json.loads((self.caso.pasta / "descobertas-codigo.json").read_text(encoding="utf-8"))
        copia["fonte"].update(id="percurso", tipo="navegacao")
        gravar(self.caso.pasta / "copia.json", copia)
        self.espera(1, "fonte percurso não conta como independente", "falta fonte independente",
                    fontes=("descobertas-codigo.json", "copia.json"))

    def test_source_rewritten_from_the_inventory(self):
        itens = [{"chave": c, "localizador": s["entrada"]}
                 for s in self.caso.inv["superficies"] for c in s["descobertas"]]
        gravar(self.caso.pasta / "eco.json", {"fonte": {"id": "eco", "tipo": "navegacao", "metodo": "lista"},
                                              "itens": itens})
        self.espera(1, "localizadores copiados do inventário", fontes=("descobertas-codigo.json", "eco.json"))


class DecisionTests(Base):
    """Challenge C: a good screen may be kept, but only with a real comparison behind it."""

    def test_kept_needs_alternative(self):
        for row in self.caso.ev:
            row.pop("alternativa", None)
        self.espera(1, "Completar inicio - falta alternativa")

    def test_kept_rejects_generic_reason(self):
        for row in self.caso.ev:
            if row["id"] == "inicio":
                row["justificativa"] = "Já está boa"
        self.espera(1, "justificativa genérico demais para esta superfície")

    def test_kept_record_is_brief_but_not_one_text_twice(self):
        for row in self.caso.ev:
            row.pop("comparacao", None)
        self.espera(0, "mantidos 2")
        for row in self.caso.ev:
            if row["id"] == "inicio":
                row["alternativa"] = row["justificativa"]
        self.espera(1, "precisam ser textos distintos")

    def test_kept_cannot_hide_an_open_flaw(self):
        self.caso.par("inicio", "celular")["abertos"] = ["Link Convites antigos sem foco visível"]
        self.espera(1, "1 falha(s) aberta(s) em registro verificado")

    def test_legacy_mode_still_accepts_a_short_reason(self):
        for row in self.caso.ev:
            if row["id"] == "inicio":
                row["justificativa"] = "Já está boa"
                del row["alternativa"]
        self.espera(0, "apenas o inventário declarado", completo=False, fontes=(), base=None)

    def test_redesign_needs_problem(self):
        del self.caso.par("obras", "celular")["problema"]
        self.espera(1, "Completar obras/celular - falta problema")

    def test_stale_evidence_after_shared_change(self):
        estilo = self.caso.pasta / "app" / "estilo.css"
        estilo.write_text(estilo.read_text(encoding="utf-8") + "h1 { letter-spacing: 0 }\n", encoding="utf-8")
        r = self.espera(1, "Evidência vencida inicio, obras, ", " - mudou depois da verificação: estilo-global",
                        "vencidos 17")
        self.assertIn("Pares verificados: 0/17", r.stdout)

    def test_metadata_only_png_is_not_a_redesign(self):
        row = self.caso.par("obras", "desktop")
        (self.caso.pasta / row["antes"]).write_bytes(png([(9, 9, 9)]))
        (self.caso.pasta / row["depois"]).write_bytes(png([(9, 9, 9)], comment=b"depois", level=1))
        self.assertNotEqual((self.caso.pasta / row["antes"]).read_bytes(), (self.caso.pasta / row["depois"]).read_bytes())
        self.espera(2, "Corrigir obras/desktop - imagens idênticas para uma alteração: os pixels não mudaram")
        self.espera(2, "os pixels não mudaram", completo=False, fontes=(), base=None)

    def test_undecodable_capture_is_flagged_for_visual_check(self):
        """A valid 16-bit PNG is outside the small decoder: fall back to bytes and say so."""
        import struct
        import zlib

        def chunk(kind, payload):
            return struct.pack(">I", len(payload)) + kind + payload + struct.pack(">I", zlib.crc32(kind + payload))
        row = self.caso.par("obras", "desktop")
        (self.caso.pasta / row["depois"]).write_bytes(
            bytes.fromhex("89504e470d0a1a0a") + chunk(b"IHDR", struct.pack(">IIBBBBB", 1, 1, 16, 2, 0, 0, 0))
            + chunk(b"IDAT", zlib.compress(bytes([0, 0, 9, 0, 9, 0, 9]))) + chunk(b"IEND", b""))
        self.espera(0, "Pixels não comparados, conferir visualmente: " + row["depois"])

    def test_theme_swap_is_not_a_per_screen_review(self):
        for row in self.caso.ev:
            if row["decisao"] == "redesenhada":
                row["mudanca"] = "Tema global trocado: nova cor de destaque e nova família tipográfica"
        r = self.espera(1, "mudança compartilhada não comprova a revisão desta tela", "incompletos 14")
        self.assertIn("Pares verificados: 3/17", r.stdout)

    def test_repeated_reason_goes_to_merit_review(self):
        for ident in ("obras", "inicio"):
            for row in self.caso.ev:
                if row["id"] == ident:
                    row.update(decisao="mantida", justificativa="A tela atual já resolve a tarefa principal sem atrito",
                               alternativa=f"Variante de {ident} com filtros laterais e resumo no topo da página",
                               comparacao=f"A variante de {ident} escondeu o destino principal no celular estreito")
        self.espera(0, "Revisar mérito (justificativa repetida)")

    def test_whole_app_request_is_not_done_while_secondary_areas_wait(self):
        secundarias = {"equipe-acesso-negado", "obra-impressa", "obras-exportar"}
        for row in self.caso.ev:
            if row["id"] in secundarias:
                for chave in [c for c in row if c not in ("id", "dispositivo")]:
                    del row[chave]
                row.update(status="pendente", motivo="Fica para depois das telas principais")
        r = self.espera(1, "Pares verificados: 14/17", "3 par(es) fora do critério de implementacao")
        self.assertIn("Retomar em obras-exportar/desktop", r.stdout)

    def test_messages_are_grouped_by_cause_and_point_where_to_resume(self):
        for row in self.caso.ev[4:]:
            for chave in [c for c in row if c not in ("id", "dispositivo")]:
                del row[chave]
            row.update(status="pendente", motivo="Ainda não inspecionada neste lote")
        r = self.espera(1, "Retomar em obras-exportar/desktop (pendente); restam 13 par(es).")
        self.assertEqual(sum(l.startswith("pendente ") for l in r.stdout.splitlines()), 1)
        self.assertEqual(json.loads(self.caso.rodar("--json").stdout)["retomar_em"], "obras-exportar/desktop")


class ModeTests(Base):
    def auditar(self, inspecao="renderizada"):
        self.caso.ev = [{"id": r["id"], "dispositivo": r["dispositivo"], "status": "auditada", "inspecao": inspecao,
                         "achados": [f"Ação principal de {r['id']} fora da ordem de leitura"],
                         "dependencias": dict(self.caso.rev)} for r in self.caso.ev]

    def test_audit_walks_everything_without_changes(self):
        self.auditar()
        r = self.caso.rodar("--modo", "auditoria", base=None)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        for trecho in ("auditados 17", "Nada foi alterado", "Pares verificados: 0/17"):
            self.assertIn(trecho, r.stdout)

    def test_audit_is_not_an_implementation(self):
        self.auditar()
        self.espera(1, "17 par(es) fora do critério de implementacao")

    def test_audit_from_code_keeps_visual_validation_pending(self):
        self.auditar("codigo")
        r = self.caso.rodar("--modo", "auditoria", base=None)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("Validação visual pendente em 17 par(es)", r.stdout)

    def test_audit_without_findings_needs_a_reason(self):
        self.auditar()
        self.caso.ev[0]["achados"] = []
        r = self.caso.rodar("--modo", "auditoria", base=None)
        self.assertEqual(r.returncode, 1, r.stdout)
        self.assertIn("falta sem_achados", r.stdout)

    def test_audit_missing_one_surface(self):
        self.auditar()
        self.caso.ev.pop()
        r = self.caso.rodar("--modo", "auditoria", base=None)
        self.assertEqual(r.returncode, 1, r.stdout)
        self.assertIn("Sem registro conceder-acesso/desktop", r.stdout)

    def previa(self):
        for row in self.caso.ev:
            if row["id"] != "obra":
                decisao = row["decisao"]
                ident, dispositivo = row["id"], row["dispositivo"]
                row.clear()
                row.update(id=ident, dispositivo=dispositivo, status="pendente", decisao=decisao,
                           motivo="Planejada: aguarda aprovação da direção demonstrada em Obra")
            else:
                row["status"] = "previa"

    def test_preview_keeps_the_approval_point(self):
        self.previa()
        r = self.caso.rodar("--modo", "previa")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        for trecho in ("em prévia 2, planejados 15", "Nada conta como implementado", "Pares verificados: 0/17"):
            self.assertIn(trecho, r.stdout)

    def test_preview_is_not_an_implementation(self):
        self.previa()
        self.espera(1, "17 par(es) fora do critério de implementacao")

    def test_preview_needs_a_demonstration_and_a_plan(self):
        self.previa()
        for row in self.caso.ev:
            if row["status"] == "previa":
                ident, dispositivo = row["id"], row["dispositivo"]
                row.clear()
                row.update(id=ident, dispositivo=dispositivo, status="pendente", motivo="Sem decisão ainda")
        r = self.caso.rodar("--modo", "previa")
        self.assertEqual(r.returncode, 1, r.stdout)
        self.assertIn("nenhuma demonstração registrada", r.stdout)
        self.assertIn("2 par(es) fora do critério de previa", r.stdout)


class SelfDeclaredInventoryTests(unittest.TestCase):
    """v0.1.0 regression: three routes exist, the inventory declares one and the check says 1/1."""

    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        from pathlib import Path
        self.pasta = Path(tmp.name)
        for rota in ("inicio", "equipe/permissoes", "conta/exportar"):
            alvo = self.pasta / "app" / rota
            alvo.mkdir(parents=True)
            (alvo / "page.tsx").write_text("export default function Page() { return <main /> }\n", encoding="utf-8")
        (self.pasta / "notas.txt").write_text(
            "/inicio | Menu > Início\n/equipe/permissoes | Menu > Equipe > Permissões\n"
            "/conta/exportar | Avatar > Exportar dados\n", encoding="utf-8")
        self.assertEqual(cli("descobrir", "codigo", self.pasta / "app", "--saida", self.pasta / "c.json").returncode, 0)
        self.assertEqual(cli("descobrir", "manual", self.pasta / "notas.txt", "--tipo", "navegacao", "--fonte",
                             "percurso", "--saida", self.pasta / "n.json").returncode, 0)
        (self.pasta / "a.png").write_bytes(png([(1, 1, 1)]))
        (self.pasta / "b.png").write_bytes(png([(2, 2, 2)]))
        gravar(self.pasta / "inv.json", [{"id": "inicio", "tela": "Início", "entrada": "/inicio", "perfil": "membro",
                                          "estado": "com dados", "tarefa": "Ver o resumo do dia",
                                          "dispositivos": ["desktop"], "nova": False, "descobertas": ["rota:/inicio"]}])
        gravar(self.pasta / "ev.json", [{
            "id": "inicio", "dispositivo": "desktop", "status": "verificada", "decisao": "redesenhada",
            "destino": "/inicio", "revisao": "local", "antes": "a.png", "depois": "b.png",
            "problema": "O resumo do dia ficava abaixo de quatro cartões sem relação com a tarefa",
            "mudanca": "O resumo do dia abre a tela e os cartões viraram uma lista de pendências",
            "teste": "Percurso do resumo até a primeira pendência com teclado e leitor de tela"}])

    def rodar(self, *extra):
        return cli("cobertura", self.pasta / "inv.json", self.pasta / "ev.json", *extra)

    def test_simple_mode_reports_only_the_declared_inventory(self):
        r = self.rodar()
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("Pares verificados: 1/1", r.stdout)
        self.assertIn("apenas o inventário declarado", r.stdout)

    def test_integral_mode_refuses_a_self_declared_denominator(self):
        r = self.rodar("--completo")
        self.assertEqual(r.returncode, 1, r.stdout)
        self.assertIn("o denominador é autodeclarado", r.stdout)

    def test_integral_mode_finds_the_two_missing_routes(self):
        r = self.rodar("--completo", "--descobertas", self.pasta / "c.json", self.pasta / "n.json",
                       "--base", self.pasta / "inv.json")
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        for trecho in ("Sem destino: rota:/conta/exportar", "Sem destino: rota:/equipe/permissoes",
                       "2 descoberta(s) sem destino", "Descobertas na união: 3. Mapeadas: 1."):
            self.assertIn(trecho, r.stdout)

    def test_discoveries_also_warn_in_simple_mode(self):
        r = self.rodar("--descobertas", self.pasta / "c.json", self.pasta / "n.json")
        self.assertEqual(r.returncode, 1, r.stdout)
        self.assertIn("Sem destino: rota:/equipe/permissoes", r.stdout)


if __name__ == "__main__":
    unittest.main()
