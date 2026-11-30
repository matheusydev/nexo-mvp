"""Dados fictícios para o frontend. Remover quando o backend integrar os models."""
from datetime import timedelta

from django.urls import reverse
from django.utils import timezone

from opportunities import mocks as op_mocks


def _dias(n):
    return timezone.now() - timedelta(days=n)


def usuarios():
    dados = [
        (1, "Usuário Exemplo", "UE", "usuario@example.com", "usuario", "ativo", 9),
        (2, "Pessoa Candidata Um", "P1", "pessoa1@example.com", "usuario", "ativo", 12),
        (3, "Pessoa Candidata Dois", "P2", "pessoa2@example.com", "usuario", "suspenso", 15),
        (4, "Coletivo Delta", "CD", "delta@example.com", "usuario", "ativo", 20),
        (5, "Administração Nexo", "AN", "admin@example.com", "admin", "ativo", 30),
    ]
    return [
        {"id": i, "nome": n, "iniciais": ini, "email": e, "tipo": t, "status": s, "cadastro": _dias(d),
         "perfil_url": reverse("accounts:profile_detail", args=[2]) if i == 2 else ""}
        for i, n, ini, e, t, s, d in dados
    ]


def oportunidades():
    denuncias = {1: 0, 2: 0, 3: 1, 4: 2}
    itens = op_mocks.oportunidades()
    for o in itens:
        o["total_denuncias"] = denuncias.get(o["id"], 0)
    return itens


def denuncias():
    def op(pk):
        o = op_mocks.oportunidade(pk)
        return {"id": pk, "titulo": o["titulo"], "autor": o["autor"]["nome"], "autor_id": 4,
                "url": reverse("opportunities:detail", args=[pk])}
    return [
        {"id": 31, "oportunidade": op(4), "denunciante": "Pessoa Candidata Um", "motivo": "Informações enganosas sobre a quantidade de vagas.", "data": _dias(0), "status": "pendente"},
        {"id": 32, "oportunidade": op(4), "denunciante": "Usuário Exemplo", "motivo": "Publicação duplicada.", "data": _dias(1), "status": "pendente"},
        {"id": 33, "oportunidade": op(3), "denunciante": "Pessoa Candidata Dois", "motivo": "Link externo não funciona.", "data": _dias(2), "status": "pendente"},
        {"id": 34, "oportunidade": op(2), "denunciante": "Coletivo Delta", "motivo": "Conteúdo fora do tema da plataforma.", "data": _dias(6), "status": "resolvida"},
    ]
