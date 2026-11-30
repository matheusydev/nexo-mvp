from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from applications.models import Application
from opportunities.models import Opportunity
from opportunities.tests import criar_oportunidade

from .models import Conversation, Message

User = get_user_model()


class ConversaTestCase(TestCase):
    def setUp(self):
        self.autor = User.objects.create_user("autor@exemplo.com", "x", full_name="Grupo Alfa")
        self.candidato = User.objects.create_user("cand@exemplo.com", "x", full_name="Bruno Lima")
        self.estranho = User.objects.create_user("x@exemplo.com", "x", full_name="Carla Dias")
        self.oportunidade = criar_oportunidade(self.autor)
        self.candidatura = Application.objects.create(user=self.candidato, opportunity=self.oportunidade)
        self.conversa = self.candidatura.conversation

    def url(self, nome="conversations:detail"):
        return reverse(nome, args=[self.conversa.pk])

    def enviar(self, usuario, corpo):
        self.client.force_login(usuario)
        return self.client.post(self.url(), {"body": corpo})


class CriacaoTests(ConversaTestCase):
    def test_candidatura_cria_a_conversa(self):
        self.assertEqual(Conversation.objects.get().application, self.candidatura)

    def test_candidatar_pela_rota_cria_uma_conversa(self):
        outra = criar_oportunidade(self.autor, title="Outra")
        self.client.force_login(self.estranho)

        self.client.post(reverse("applications:apply"), {"opportunity": outra.pk})
        self.client.post(reverse("applications:apply"), {"opportunity": outra.pk})

        self.assertEqual(Conversation.objects.filter(application__opportunity=outra).count(), 1)


class EnviarTests(ConversaTestCase):
    def test_participantes_enviam_com_prg(self):
        resposta = self.enviar(self.candidato, "  Olá! Tenho interesse.  ")
        self.enviar(self.autor, "Que bom!")

        self.assertRedirects(resposta, self.url())
        self.assertEqual(
            list(Message.objects.values_list("sender__email", "body")),
            [("cand@exemplo.com", "Olá! Tenho interesse."), ("autor@exemplo.com", "Que bom!")],
        )

    def test_mensagem_vazia_e_recusada(self):
        resposta = self.enviar(self.candidato, "   ")

        self.assertEqual(resposta.status_code, 400)
        self.assertContains(resposta, "Escreva uma mensagem.", status_code=400)
        self.assertFalse(Message.objects.exists())

    def test_quem_nao_participa_nao_ve_nem_envia(self):
        self.client.force_login(self.estranho)

        self.assertEqual(self.client.get(self.url()).status_code, 404)
        self.assertEqual(self.enviar(self.estranho, "Oi").status_code, 404)
        self.assertEqual(self.client.get(self.url("conversations:messages")).status_code, 404)
        self.assertFalse(Message.objects.exists())

    def test_candidatura_recusada_encerra_a_conversa(self):
        self.candidatura.status = Application.Status.RECUSADA
        self.candidatura.save()

        self.assertEqual(self.enviar(self.candidato, "Oi").status_code, 403)
        self.assertContains(self.client.get(self.url()), "Esta conversa foi encerrada.")
        self.assertFalse(Message.objects.exists())

    def test_oportunidade_encerrada_encerra_a_conversa(self):
        self.oportunidade.status = Opportunity.Status.ENCERRADA
        self.oportunidade.save()

        self.assertEqual(self.enviar(self.autor, "Oi").status_code, 403)


class LeituraTests(ConversaTestCase):
    def test_lista_conta_nao_lidas_e_abrir_marca_como_lidas(self):
        self.enviar(self.candidato, "Primeira")
        self.enviar(self.candidato, "Segunda")
        self.client.force_login(self.autor)

        # Outra conversa mais recente fica aberta na caixa de entrada; a do candidato segue não lida.
        segunda = Application.objects.create(user=self.estranho, opportunity=self.oportunidade).conversation
        Message.objects.create(conversation=segunda, sender=self.estranho, body="Oi")
        lista = self.client.get(reverse("conversations:list")).context["conversas"]
        self.assertEqual([(c.pk, c.nao_lidas) for c in lista], [(segunda.pk, 0), (self.conversa.pk, 2)])
        self.assertEqual(lista[1].ultima_mensagem, "Segunda")

        self.client.get(self.url())
        self.assertFalse(Message.objects.filter(read_at__isnull=True).exists())

    def test_mensagens_proprias_nao_contam_como_nao_lidas(self):
        self.enviar(self.candidato, "Oi")

        lista = self.client.get(reverse("conversations:list")).context["conversas"]

        self.assertEqual(lista[0].nao_lidas, 0)
        self.assertIsNone(Message.objects.get().read_at)

    def test_consulta_periodica_devolve_os_itens_e_marca_como_lidas(self):
        self.enviar(self.candidato, "Mensagem nova")
        self.client.force_login(self.autor)

        resposta = self.client.get(self.url("conversations:messages"))

        self.assertContains(resposta, "Mensagem nova")
        self.assertNotContains(resposta, "<html")
        self.assertIsNotNone(Message.objects.get().read_at)

    def test_pagina_informa_a_url_da_consulta(self):
        self.client.force_login(self.autor)

        self.assertContains(self.client.get(self.url()), f'data-atualizar-url="{self.url("conversations:messages")}"')
