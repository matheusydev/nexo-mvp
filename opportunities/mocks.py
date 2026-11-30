"""Dados fictícios para o frontend. Remover quando o backend integrar os models."""
from datetime import date, timedelta

from django.utils import timezone

# Categorias do PDF (seção "Público e categorias").
CATEGORIAS = [
    {"slug": "vagas", "nome": "Vagas", "icone": "maleta"},
    {"slug": "estagios", "nome": "Estágios", "icone": "estagio"},
    {"slug": "freelances", "nome": "Freelances", "icone": "freelance"},
    {"slug": "editais", "nome": "Editais", "icone": "edital"},
    {"slug": "hackathons", "nome": "Hackathons", "icone": "hackathon"},
    {"slug": "projetos", "nome": "Projetos", "icone": "projeto"},
]
_CAT = {c["slug"]: c for c in CATEGORIAS}

USUARIO = {"nome": "Usuário Exemplo", "iniciais": "UE", "perfil_progresso": 60}


def _agora(**delta):
    return timezone.now() - timedelta(**delta)


def oportunidades():
    return [
        {
            "id": 1,
            "modalidade": "recrutamento",
            "autor": {"nome": "Grupo de Estudos Alfa", "iniciais": "GA"},
            "publicado_em": _agora(hours=3),
            "titulo": "Equipe para aplicativo de caronas solidárias",
            "descricao": "Projeto de extensão que precisa de pessoas para interface, back-end e testes. Encontros semanais on-line.",
            "categoria": _CAT["projetos"],
            "habilidades": ["Python", "Django", "UX", "Testes", "SQL"],
            "integrantes": 2,
            "total_integrantes": 5,
            "vagas_abertas": 3,
            "status": "aberta",
        },
        {
            "id": 2,
            "modalidade": "divulgacao",
            "autor": {"nome": "Coordenação de Pesquisa Beta", "iniciais": "CB"},
            "publicado_em": _agora(hours=7),
            "titulo": "Edital de bolsas de iniciação científica",
            "descricao": "Seleção de bolsistas para projetos de pesquisa em diversas áreas do conhecimento.",
            "categoria": _CAT["editais"],
            "habilidades": ["Pesquisa", "Escrita acadêmica"],
            "prazo": date.today() + timedelta(days=20),
            "link": "https://example.com/edital",
            "status": "aberta",
        },
        {
            "id": 3,
            "modalidade": "divulgacao",
            "autor": {"nome": "Empresa Gama", "iniciais": "EG"},
            "publicado_em": _agora(days=1),
            "titulo": "Estágio em análise de dados",
            "descricao": "Vaga de estágio híbrido para estudantes a partir do 3º período.",
            "categoria": _CAT["estagios"],
            "habilidades": ["Excel", "Python", "Estatística"],
            "prazo": date.today() + timedelta(days=9),
            "link": "https://example.com/estagio",
            "status": "aberta",
        },
        {
            "id": 4,
            "modalidade": "recrutamento",
            "autor": {"nome": "Coletivo Delta", "iniciais": "CD"},
            "publicado_em": _agora(days=4),
            "titulo": "Time para hackathon de cidades inteligentes",
            "descricao": "Buscamos pessoas de design e desenvolvimento para formar um time de quatro integrantes.",
            "categoria": _CAT["hackathons"],
            "habilidades": ["Figma", "JavaScript"],
            "integrantes": 4,
            "total_integrantes": 4,
            "vagas_abertas": 0,
            "status": "encerrada",
        },
    ]


def atividade_recente():
    return [
        {"tipo": "enviada", "titulo": "Candidatura enviada", "detalhe": "Equipe para aplicativo de caronas solidárias", "quando": _agora(hours=2)},
        {"tipo": "aceita", "titulo": "Candidatura aceita", "detalhe": "Time para hackathon de cidades inteligentes", "quando": _agora(days=1)},
        {"tipo": "recusada", "titulo": "Candidatura recusada", "detalhe": "Monitoria de algoritmos", "quando": _agora(days=3)},
    ]
