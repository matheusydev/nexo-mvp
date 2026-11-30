"""Dados fictícios para o frontend. Remover quando o backend integrar os models."""
from datetime import timedelta

from django.urls import reverse
from django.utils import timezone

from opportunities import mocks as op_mocks


def _ha(**delta):
    return timezone.now() - timedelta(**delta)


def _oportunidade(pk):
    o = op_mocks.oportunidade(pk)
    return {"id": o["id"], "titulo": o["titulo"], "autor": o["autor"]["nome"],
            "categoria": o["categoria"], "url": reverse("opportunities:detail", args=[pk])}


def conversas():
    return [
        {
            "id": 1,
            "contato": {"nome": "Pessoa Candidata Um", "iniciais": "P1"},
            "oportunidade": _oportunidade(1),
            "nao_lidas": 1,
            "ativa": True,
            "mensagens": [
                {"minha": False, "texto": "Olá! Vi a vaga e tenho interesse em participar da equipe.", "enviada_em": _ha(minutes=50)},
                {"minha": True, "texto": "Olá! Que bom. Pode contar um pouco da sua experiência?", "enviada_em": _ha(minutes=42)},
                {"minha": False, "texto": "Já fiz dois projetos com Django na faculdade e gosto de testes.", "enviada_em": _ha(minutes=30)},
                {"minha": False, "texto": "Podemos conversar sobre a disponibilidade?", "enviada_em": _ha(minutes=5)},
            ],
        },
        {
            "id": 2,
            "contato": {"nome": "Coletivo Delta", "iniciais": "CD"},
            "oportunidade": _oportunidade(4),
            "nao_lidas": 0,
            "ativa": False,
            "mensagens": [
                {"minha": True, "texto": "Obrigado pelo retorno! Fico à disposição.", "enviada_em": _ha(days=1, hours=2)},
                {"minha": False, "texto": "Combinado, te envio os detalhes do evento.", "enviada_em": _ha(days=1)},
            ],
        },
        {
            "id": 3,
            "contato": {"nome": "Pessoa Candidata Dois", "iniciais": "P2"},
            "oportunidade": _oportunidade(1),
            "nao_lidas": 0,
            "ativa": True,
            "mensagens": [
                {"minha": False, "texto": "Certo, agradeço o retorno!", "enviada_em": _ha(days=6)},
            ],
        },
    ]
