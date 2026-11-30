from datetime import date, timedelta

from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from applications.models import Application

from .models import Opportunity

User = get_user_model()


def criar_oportunidade(author, **campos):
    dados = {
        "modality": Opportunity.Modality.RECRUTAMENTO, "title": "Equipe de app", "category": "projetos",
        "format": "remoto", "description": "Projeto de extensão.", "slots": 3, "skills": ["Python"],
    }
    dados.update(campos)
    return Opportunity.objects.create(author=author, **dados)


class OportunidadeTestCase(TestCase):
    def setUp(self):
        self.autor = User.objects.create_user("autor@exemplo.com", "x", full_name="Grupo de Estudos Alfa")
        self.outro = User.objects.create_user("outro@exemplo.com", "x", full_name="Bruno Lima")
        self.client.force_login(self.autor)


class FeedTests(OportunidadeTestCase):
    def test_lista_filtra_por_categoria_e_busca(self):
        app = criar_oportunidade(self.autor, title="Aplicativo de caronas")
        criar_oportunidade(self.autor, title="Edital de bolsas", category="editais")

        por_categoria = self.client.get(reverse("inicio"), {"categoria": "projetos"}).context["oportunidades"]
        por_busca = self.client.get(reverse("inicio"), {"q": "CARONAS"}).context["oportunidades"]
        por_autor = self.client.get(reverse("inicio"), {"q": "alfa"}).context["oportunidades"]

        self.assertEqual(list(por_categoria), [app])
        self.assertEqual(list(por_busca), [app])
        self.assertEqual(len(por_autor), 2)

    def test_mais_recentes_primeiro(self):
        antiga = criar_oportunidade(self.autor, title="Antiga")
        nova = criar_oportunidade(self.autor, title="Nova")

        self.assertEqual(list(self.client.get(reverse("inicio")).context["oportunidades"]), [nova, antiga])

    def test_cartao_mostra_autor_e_vagas_restantes(self):
        o = criar_oportunidade(self.autor, slots=3)
        Application.objects.create(user=self.outro, opportunity=o, status=Application.Status.ACEITA)

        resposta = self.client.get(reverse("inicio"))

        self.assertContains(resposta, "Grupo de Estudos Alfa")
        self.assertContains(resposta, "2 de 4 integrantes")
        self.assertContains(resposta, "2 vagas abertas")

    def test_atividade_recente_lista_candidaturas_do_usuario(self):
        o = criar_oportunidade(self.outro, title="Time de hackathon")
        Application.objects.create(user=self.autor, opportunity=o, status=Application.Status.ACEITA)

        atividades = self.client.get(reverse("inicio")).context["atividades"]

        self.assertEqual([(a["tipo"], a["detalhe"]) for a in atividades], [("aceita", "Time de hackathon")])


class DetalhesTests(OportunidadeTestCase):
    def test_autor_ve_acoes_de_autor(self):
        o = criar_oportunidade(self.autor)

        contexto = self.client.get(o.get_absolute_url()).context

        self.assertTrue(contexto["eh_autor"])
        self.assertFalse(contexto["ja_candidatou"])

    def test_candidato_ve_candidatura_enviada(self):
        o = criar_oportunidade(self.outro)
        Application.objects.create(user=self.autor, opportunity=o)

        contexto = self.client.get(o.get_absolute_url()).context

        self.assertFalse(contexto["eh_autor"])
        self.assertTrue(contexto["ja_candidatou"])

    def test_inexistente_da_404(self):
        self.assertEqual(self.client.get(reverse("opportunities:detail", args=[999])).status_code, 404)


class CriarTests(OportunidadeTestCase):
    def post(self, **campos):
        dados = {"title": "Edital de bolsas", "category": "editais", "format": "presencial", "duration": "12 meses",
                 "description": "Seleção de bolsistas.", "skills": "Pesquisa, pesquisa , Escrita acadêmica"}
        dados.update(campos)
        return self.client.post(reverse("opportunities:create"), dados)

    def test_divulgacao_valida_salva_com_autor_e_vai_para_detalhes(self):
        prazo = date.today() + timedelta(days=20)
        resposta = self.post(modality="divulgacao", link="https://example.com/edital", deadline=prazo.isoformat())

        o = Opportunity.objects.get()
        self.assertRedirects(resposta, o.get_absolute_url())
        self.assertEqual(o.author, self.autor)
        self.assertEqual(o.deadline, prazo)
        self.assertIsNone(o.slots)
        self.assertEqual(o.skills, ["Pesquisa", "Escrita acadêmica"])

    def test_divulgacao_exige_link_e_prazo(self):
        form = self.post(modality="divulgacao").context["form"]

        self.assertIn("link", form.errors)
        self.assertIn("deadline", form.errors)
        self.assertFalse(Opportunity.objects.exists())

    def test_recrutamento_exige_vagas_e_ignora_link(self):
        sem_vagas = self.post(modality="recrutamento").context["form"]
        self.assertIn("slots", sem_vagas.errors)

        self.post(modality="recrutamento", slots="2", link="nao-e-url")
        o = Opportunity.objects.get()
        self.assertEqual((o.slots, o.link), (2, ""))

    def test_vagas_precisam_ser_ao_menos_1(self):
        form = self.post(modality="recrutamento", slots="0").context["form"]

        self.assertIn("slots", form.errors)

    def test_no_maximo_10_habilidades(self):
        form = self.post(modality="recrutamento", slots="2", skills=",".join(f"h{i}" for i in range(11))).context["form"]

        self.assertIn("skills", form.errors)

    def test_tipo_na_url_pre_seleciona_modalidade(self):
        resposta = self.client.get(reverse("opportunities:create"), {"tipo": "recrutamento"})

        self.assertEqual(resposta.context["form"]["modality"].value(), "recrutamento")


class EditarTests(OportunidadeTestCase):
    def test_so_o_autor_edita(self):
        o = criar_oportunidade(self.outro)

        self.assertEqual(self.client.get(reverse("opportunities:edit", args=[o.pk])).status_code, 403)
        resposta = self.client.post(reverse("opportunities:edit", args=[o.pk]), {"title": "Invadido"})
        self.assertEqual(resposta.status_code, 403)

    def test_formulario_vem_preenchido(self):
        o = criar_oportunidade(self.autor, modality="divulgacao", slots=None, link="https://example.com",
                               deadline=date(2026, 12, 20), skills=["Python", "SQL"])

        resposta = self.client.get(reverse("opportunities:edit", args=[o.pk]))

        self.assertContains(resposta, 'value="2026-12-20"')
        self.assertContains(resposta, 'value="Python, SQL"')

    def test_vagas_nao_ficam_abaixo_dos_aceitos(self):
        o = criar_oportunidade(self.autor, slots=3)
        for email in ("a@x.com", "b@x.com"):
            candidato = User.objects.create_user(email, "x", full_name="C")
            Application.objects.create(user=candidato, opportunity=o, status=Application.Status.ACEITA)

        resposta = self.client.post(reverse("opportunities:edit", args=[o.pk]), {
            "modality": "recrutamento", "title": o.title, "category": o.category, "format": o.format,
            "description": o.description, "slots": "1",
        })

        self.assertIn("slots", resposta.context["form"].errors)
        o.refresh_from_db()
        self.assertEqual(o.slots, 3)

    def test_nao_muda_modalidade_com_candidaturas(self):
        o = criar_oportunidade(self.autor)
        Application.objects.create(user=self.outro, opportunity=o)

        resposta = self.client.post(reverse("opportunities:edit", args=[o.pk]), {
            "modality": "divulgacao", "title": o.title, "category": o.category, "format": o.format,
            "description": o.description, "link": "https://example.com", "deadline": "2026-12-20",
        })

        self.assertIn("modality", resposta.context["form"].errors)


class EncerrarExcluirTests(OportunidadeTestCase):
    def test_autor_encerra_e_volta_para_a_pagina_de_origem(self):
        o = criar_oportunidade(self.autor)

        resposta = self.client.post(reverse("opportunities:close"), {"opportunity": o.pk, "next": "/atividade/"})

        self.assertRedirects(resposta, "/atividade/", fetch_redirect_response=False)
        o.refresh_from_db()
        self.assertEqual(o.status, Opportunity.Status.ENCERRADA)

    def test_encerrar_ignora_next_externo(self):
        o = criar_oportunidade(self.autor)

        resposta = self.client.post(reverse("opportunities:close"), {"opportunity": o.pk, "next": "https://mal.com/"})

        self.assertRedirects(resposta, o.get_absolute_url())

    def test_autor_exclui_com_candidaturas(self):
        o = criar_oportunidade(self.autor)
        Application.objects.create(user=self.outro, opportunity=o)

        resposta = self.client.post(reverse("opportunities:delete"), {"opportunity": o.pk})

        self.assertRedirects(resposta, reverse("applications:activity"), fetch_redirect_response=False)
        self.assertFalse(Opportunity.objects.exists())
        self.assertFalse(Application.objects.exists())

    def test_outro_usuario_nao_encerra_nem_exclui(self):
        o = criar_oportunidade(self.outro)

        for rota in ("opportunities:close", "opportunities:delete"):
            with self.subTest(rota=rota):
                self.assertEqual(self.client.post(reverse(rota), {"opportunity": o.pk}).status_code, 403)
        o.refresh_from_db()
        self.assertEqual(o.status, Opportunity.Status.ABERTA)

    def test_so_aceita_post(self):
        self.assertEqual(self.client.get(reverse("opportunities:close")).status_code, 405)
