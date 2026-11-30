"""Dados fictícios para o frontend. Remover quando o backend integrar os models."""
from datetime import timedelta

from django.urls import reverse
from django.utils import timezone

from opportunities import mocks as op_mocks


def _ha(**delta):
    return timezone.now() - timedelta(**delta)


def minhas_oportunidades():
    """Publicações do usuário logado (usa as oportunidades fictícias do feed)."""
    itens = op_mocks.oportunidades()
    candidatos = {1: 3, 4: 5}
    for o in itens:
        o["total_candidatos"] = candidatos.get(o["id"], 0)
    return itens


def minhas_candidaturas():
    return [
        {"id": 11, "status": "pendente", "enviada_em": _ha(hours=2),
         "oportunidade": {"id": 1, "titulo": "Equipe para aplicativo de caronas solidárias", "autor": "Grupo de Estudos Alfa",
                          "url": reverse("opportunities:detail", args=[1])}},
        {"id": 12, "status": "aceita", "enviada_em": _ha(days=2),
         "oportunidade": {"id": 4, "titulo": "Time para hackathon de cidades inteligentes", "autor": "Coletivo Delta",
                          "url": reverse("opportunities:detail", args=[4])}},
        {"id": 13, "status": "recusada", "enviada_em": _ha(days=6),
         "oportunidade": {"id": 5, "titulo": "Monitoria de algoritmos", "autor": "Núcleo Épsilon", "url": ""}},
    ]


def candidaturas_recebidas():
    return [
        {"id": 21, "status": "pendente", "recebida_em": _ha(hours=1),
         "candidato": {"nome": "Pessoa Candidata Um", "iniciais": "P1"},
         "oportunidade": {"id": 1, "titulo": "Equipe para aplicativo de caronas solidárias", "vagas_abertas": 3}},
        {"id": 22, "status": "pendente", "recebida_em": _ha(hours=5),
         "candidato": {"nome": "Pessoa Candidata Dois", "iniciais": "P2"},
         "oportunidade": {"id": 1, "titulo": "Equipe para aplicativo de caronas solidárias", "vagas_abertas": 3}},
        {"id": 23, "status": "aceita", "recebida_em": _ha(days=1),
         "candidato": {"nome": "Pessoa Candidata Três", "iniciais": "P3"},
         "oportunidade": {"id": 1, "titulo": "Equipe para aplicativo de caronas solidárias", "vagas_abertas": 3}},
        {"id": 24, "status": "pendente", "recebida_em": _ha(days=3),
         "candidato": {"nome": "Pessoa Candidata Quatro", "iniciais": "P4"},
         "oportunidade": {"id": 4, "titulo": "Time para hackathon de cidades inteligentes", "vagas_abertas": 0}},
        {"id": 25, "status": "recusada", "recebida_em": _ha(days=4),
         "candidato": {"nome": "Pessoa Candidata Cinco", "iniciais": "P5"},
         "oportunidade": {"id": 4, "titulo": "Time para hackathon de cidades inteligentes", "vagas_abertas": 0}},
    ]
