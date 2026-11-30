from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from opportunities.models import Opportunity
from opportunities.tests import criar_oportunidade

from .models import Application

User = get_user_model()


class CandidaturaTestCase(TestCase):
    def setUp(self):
        self.autor = User.objects.create_user("autor@exemplo.com", "x", full_name="Grupo Alfa")
        self.candidato = User.objects.create_user("cand@exemplo.com", "x", full_name="Bruno Lima")
        self.oportunidade = criar_oportunidade(self.autor, slots=1)


class CandidatarTests(CandidaturaTestCase):
    def candidatar(self, oportunidade=None):
        self.client.force_login(self.candidato)
        return self.client.post(reverse("applications:apply"), {"opportunity": (oportunidade or self.oportunidade).pk})

    def test_candidatura_fica_pendente_e_volta_para_os_detalhes(self):
        resposta = self.candidatar()

        self.assertRedirects(resposta, self.oportunidade.get_absolute_url())
        candidatura = Application.objects.get()
        self.assertEqual((candidatura.user, candidatura.status), (self.candidato, Application.Status.PENDENTE))

    def test_nao_duplica_candidatura(self):
        self.candidatar()
        self.candidatar()

        self.assertEqual(Application.objects.count(), 1)

    def test_nao_se_candidata_a_propria_publicacao(self):
        self.client.force_login(self.autor)

        resposta = self.client.post(reverse("applications:apply"), {"opportunity": self.oportunidade.pk})

        self.assertEqual(resposta.status_code, 403)
        self.assertFalse(Application.objects.exists())

    def test_publicacao_encerrada_nao_recebe_candidaturas(self):
        self.oportunidade.status = Opportunity.Status.ENCERRADA
        self.oportunidade.save()

        self.assertEqual(self.candidatar().status_code, 403)
        self.assertFalse(Application.objects.exists())

    def test_divulgacao_nao_recebe_candidaturas(self):
        divulgacao = criar_oportunidade(self.autor, modality="divulgacao", slots=None, link="https://example.com")

        self.assertEqual(self.candidatar(divulgacao).status_code, 403)


class DecidirTests(CandidaturaTestCase):
    def setUp(self):
        super().setUp()
        self.candidatura = Application.objects.create(user=self.candidato, opportunity=self.oportunidade)
        self.client.force_login(self.autor)

    def decidir(self, decisao, candidatura=None, **extra):
        return self.client.post(reverse("applications:decide"), {
            "application": (candidatura or self.candidatura).pk, "decision": decisao, **extra,
        })

    def test_autor_aceita_e_volta_para_a_lista(self):
        resposta = self.decidir("accept", next="/atividade/?aba=recebidas&oportunidade=1")

        self.assertRedirects(resposta, "/atividade/?aba=recebidas&oportunidade=1", fetch_redirect_response=False)
        self.candidatura.refresh_from_db()
        self.assertEqual(self.candidatura.status, Application.Status.ACEITA)

    def test_autor_recusa(self):
        self.decidir("reject")

        self.candidatura.refresh_from_db()
        self.assertEqual(self.candidatura.status, Application.Status.RECUSADA)

    def test_so_o_autor_avalia(self):
        self.client.force_login(self.candidato)

        self.assertEqual(self.decidir("accept").status_code, 403)
        self.candidatura.refresh_from_db()
        self.assertEqual(self.candidatura.status, Application.Status.PENDENTE)

    def test_nao_aceita_acima_do_limite_de_vagas(self):
        outro = User.objects.create_user("outro@exemplo.com", "x", full_name="Carla")
        segunda = Application.objects.create(user=outro, opportunity=self.oportunidade)

        self.decidir("accept")
        self.decidir("accept", candidatura=segunda)

        segunda.refresh_from_db()
        self.assertEqual(segunda.status, Application.Status.PENDENTE)
        self.assertEqual(self.oportunidade.applications.filter(status=Application.Status.ACEITA).count(), 1)

    def test_nao_aceita_em_publicacao_encerrada(self):
        self.oportunidade.status = Opportunity.Status.ENCERRADA
        self.oportunidade.save()

        self.decidir("accept")

        self.candidatura.refresh_from_db()
        self.assertEqual(self.candidatura.status, Application.Status.PENDENTE)

    def test_decisao_ja_tomada_nao_muda(self):
        self.decidir("reject")
        self.decidir("accept")

        self.candidatura.refresh_from_db()
        self.assertEqual(self.candidatura.status, Application.Status.RECUSADA)


class AtividadeTests(CandidaturaTestCase):
    def setUp(self):
        super().setUp()
        self.outra = criar_oportunidade(self.autor, title="Outra equipe", slots=2)
        Application.objects.create(user=self.candidato, opportunity=self.oportunidade, status="aceita")
        Application.objects.create(user=self.candidato, opportunity=self.outra)

    def lista(self, usuario, aba, **params):
        self.client.force_login(usuario)
        resposta = self.client.get(reverse("applications:activity"), {"aba": aba, **params})
        return list(resposta.context["paginas"][aba])

    def test_abas_mostram_dados_do_usuario(self):
        self.assertEqual(len(self.lista(self.autor, "oportunidades")), 2)
        self.assertEqual(len(self.lista(self.autor, "recebidas")), 2)
        self.assertEqual(self.lista(self.autor, "candidaturas"), [])
        self.assertEqual(len(self.lista(self.candidato, "candidaturas")), 2)
        self.assertEqual(self.lista(self.candidato, "recebidas"), [])

    def test_filtros_de_status_e_oportunidade(self):
        aceitas = self.lista(self.candidato, "candidaturas", status="aceita")
        da_outra = self.lista(self.autor, "recebidas", oportunidade=self.outra.pk)

        self.assertEqual([c.opportunity for c in aceitas], [self.oportunidade])
        self.assertEqual([c.opportunity for c in da_outra], [self.outra])

    def test_filtro_de_oportunidade_de_outro_usuario_da_404(self):
        self.client.force_login(self.candidato)

        resposta = self.client.get(reverse("applications:activity"), {"aba": "recebidas", "oportunidade": self.outra.pk})

        self.assertEqual(resposta.status_code, 404)

    def test_contagens_das_minhas_oportunidades(self):
        oportunidades = {o.pk: o for o in self.lista(self.autor, "oportunidades")}

        self.assertEqual(oportunidades[self.oportunidade.pk].total_candidatos, 1)
        self.assertEqual(oportunidades[self.oportunidade.pk].vagas_abertas, 0)
        self.assertEqual(oportunidades[self.outra.pk].vagas_abertas, 2)

    def test_paginacao_mantem_filtros(self):
        for i in range(11):
            usuario = User.objects.create_user(f"u{i}@exemplo.com", "x", full_name=f"Pessoa {i}")
            Application.objects.create(user=usuario, opportunity=self.outra)
        self.client.force_login(self.autor)

        resposta = self.client.get(reverse("applications:activity"), {"aba": "recebidas", "oportunidade": self.outra.pk})

        self.assertContains(resposta, f"?aba=recebidas&amp;oportunidade={self.outra.pk}&amp;page=2")
