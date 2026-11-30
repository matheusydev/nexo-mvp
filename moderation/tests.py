from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from applications.models import Application
from opportunities.models import Opportunity
from opportunities.tests import criar_oportunidade

from .models import ModerationAction, Report

User = get_user_model()


class ModeracaoTestCase(TestCase):
    def setUp(self):
        self.staff = User.objects.create_user("admin@exemplo.com", "x", full_name="Administração", is_staff=True)
        self.autor = User.objects.create_user("autor@exemplo.com", "x", full_name="Grupo Alfa")
        self.denunciante = User.objects.create_user("den@exemplo.com", "x", full_name="Bruno Lima")
        self.oportunidade = criar_oportunidade(self.autor, title="Equipe suspeita")
        self.denuncia = Report.objects.create(opportunity=self.oportunidade, reporter=self.denunciante,
                                              reason="Informações enganosas.")

    def post(self, rota, usuario=None, **dados):
        self.client.force_login(usuario or self.staff)
        return self.client.post(reverse(rota), dados)


class DenunciarTests(ModeracaoTestCase):
    def test_usuario_denuncia_e_volta_para_a_pagina(self):
        resposta = self.post("moderation:report", self.denunciante, opportunity=self.oportunidade.pk,
                             reason="Link quebrado.", next="/")

        self.assertRedirects(resposta, "/", fetch_redirect_response=False)
        nova = Report.objects.get(reason="Link quebrado.")
        self.assertEqual((nova.reporter, nova.status, nova.opportunity_title),
                         (self.denunciante, Report.Status.PENDENTE, "Equipe suspeita"))

    def test_motivo_e_obrigatorio(self):
        resposta = self.post("moderation:report", self.denunciante, opportunity=self.oportunidade.pk, reason="  ")

        self.assertEqual(resposta.status_code, 400)
        self.assertEqual(Report.objects.count(), 1)


class AcessoTests(ModeracaoTestCase):
    def test_so_staff_acessa_a_administracao_e_as_acoes(self):
        self.client.force_login(self.autor)
        self.assertEqual(self.client.get(reverse("moderation:index")).status_code, 403)

        for rota, dados in (
            ("moderation:suspend", {"user": self.denunciante.pk, "reason": "x"}),
            ("moderation:reactivate", {"user": self.denunciante.pk}),
            ("moderation:remove", {"opportunity": self.oportunidade.pk, "reason": "x"}),
            ("moderation:dismiss", {"report": self.denuncia.pk}),
        ):
            with self.subTest(rota=rota):
                self.assertEqual(self.post(rota, self.autor, **dados).status_code, 403)
        self.assertTrue(Opportunity.objects.exists())
        self.assertFalse(ModerationAction.objects.exists())

    def test_menu_mostra_administracao_so_para_staff(self):
        link = f'href="{reverse("moderation:index")}"'
        self.client.force_login(self.autor)
        self.assertNotContains(self.client.get(reverse("inicio")), link)

        self.client.force_login(self.staff)
        self.assertContains(self.client.get(reverse("inicio")), link)


class AcoesTests(ModeracaoTestCase):
    def test_suspender_a_partir_da_denuncia_resolve_e_registra(self):
        resposta = self.post("moderation:suspend", user=self.autor.pk, reason="Golpe.", report=self.denuncia.pk,
                             next="/administracao/?aba=denuncias")

        self.assertRedirects(resposta, "/administracao/?aba=denuncias", fetch_redirect_response=False)
        self.autor.refresh_from_db()
        self.denuncia.refresh_from_db()
        self.assertTrue(self.autor.is_suspended)
        self.assertEqual(self.denuncia.status, Report.Status.RESOLVIDA)
        acao = ModerationAction.objects.get()
        self.assertEqual((acao.kind, acao.staff, acao.user, acao.reason),
                         (ModerationAction.Kind.SUSPEND, self.staff, self.autor, "Golpe."))

    def test_suspender_exige_motivo_e_nao_atinge_staff(self):
        self.assertEqual(self.post("moderation:suspend", user=self.autor.pk, reason="").status_code, 400)
        self.assertEqual(self.post("moderation:suspend", user=self.staff.pk, reason="x").status_code, 400)
        self.autor.refresh_from_db()
        self.assertFalse(self.autor.is_suspended)

    def test_denuncia_precisa_ser_sobre_o_usuario_suspenso(self):
        resposta = self.post("moderation:suspend", user=self.denunciante.pk, reason="x", report=self.denuncia.pk)

        self.assertEqual(resposta.status_code, 400)

    def test_reativar(self):
        self.autor.is_suspended = True
        self.autor.save()

        self.post("moderation:reactivate", user=self.autor.pk)

        self.autor.refresh_from_db()
        self.assertFalse(self.autor.is_suspended)

    def test_remover_apaga_publicacao_e_resolve_todas_as_denuncias(self):
        outra = Report.objects.create(opportunity=self.oportunidade, reporter=self.staff, reason="Duplicada.")
        Application.objects.create(user=self.denunciante, opportunity=self.oportunidade)

        self.post("moderation:remove", opportunity=self.oportunidade.pk, reason="Conteúdo enganoso.",
                  report=self.denuncia.pk)

        self.assertFalse(Opportunity.objects.exists())
        self.assertFalse(Application.objects.exists())
        for denuncia in (self.denuncia, outra):
            denuncia.refresh_from_db()
            self.assertEqual((denuncia.status, denuncia.opportunity, denuncia.titulo),
                             (Report.Status.RESOLVIDA, None, "Equipe suspeita"))
        acao = ModerationAction.objects.get()
        self.assertEqual((acao.opportunity_title, acao.reason, acao.user), ("Equipe suspeita", "Conteúdo enganoso.", self.autor))

    def test_descartar_resolve_sem_mexer_na_publicacao(self):
        self.post("moderation:dismiss", report=self.denuncia.pk)

        self.denuncia.refresh_from_db()
        self.assertEqual(self.denuncia.status, Report.Status.RESOLVIDA)
        self.assertTrue(Opportunity.objects.exists())

    def test_denuncia_sobrevive_quando_o_autor_exclui_a_publicacao(self):
        self.post("opportunities:delete", self.autor, opportunity=self.oportunidade.pk)

        self.denuncia.refresh_from_db()
        self.assertEqual((self.denuncia.opportunity, self.denuncia.titulo), (None, "Equipe suspeita"))
        self.client.force_login(self.staff)
        self.assertContains(self.client.get(reverse("moderation:index"), {"aba": "denuncias"}), "publicação removida")


class PainelTests(ModeracaoTestCase):
    def pagina(self, **params):
        self.client.force_login(self.staff)
        resposta = self.client.get(reverse("moderation:index"), params)
        return resposta.context

    def test_totais(self):
        self.autor.is_suspended = True
        self.autor.save()

        totais = self.pagina()["totais"]

        self.assertEqual(totais, {"usuarios": 3, "suspensos": 1, "oportunidades": 1, "abertas": 1,
                                  "denuncias": 1, "pendentes": 1})

    def test_filtros_por_aba(self):
        self.autor.is_suspended = True
        self.autor.save()
        Report.objects.create(opportunity=self.oportunidade, reporter=self.staff, reason="x", status="resolvida")

        suspensos = self.pagina(aba="usuarios", status="suspenso")["paginas"]["usuarios"]
        admins = self.pagina(aba="usuarios", tipo="admin")["paginas"]["usuarios"]
        pendentes = self.pagina(aba="denuncias")["paginas"]["denuncias"]
        todas = self.pagina(aba="denuncias", status="todos")["paginas"]["denuncias"]
        divulgacoes = self.pagina(aba="oportunidades", tipo="divulgacao")["paginas"]["oportunidades"]

        self.assertEqual(list(suspensos), [self.autor])
        self.assertEqual(list(admins), [self.staff])
        self.assertEqual(list(pendentes), [self.denuncia])
        self.assertEqual(len(todas), 2)
        self.assertEqual(list(divulgacoes), [])

    def test_contagem_de_denuncias_por_oportunidade(self):
        oportunidades = self.pagina(aba="oportunidades")["paginas"]["oportunidades"]

        self.assertEqual(oportunidades[0].total_denuncias, 1)
