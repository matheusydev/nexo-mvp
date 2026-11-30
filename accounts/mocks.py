"""Dados fictícios para o frontend. Remover quando o backend integrar os models."""
from opportunities.mocks import CATEGORIAS

_CAT = {c["slug"]: c for c in CATEGORIAS}

FORMATOS = [("remoto", "Remoto"), ("presencial", "Presencial"), ("hibrido", "Híbrido")]
DISPONIBILIDADES = [("integral", "Tempo integral"), ("meio_periodo", "Meio período"), ("flexivel", "Horários flexíveis")]


def _perfil(**dados):
    dados["interesses"] = [_CAT[s] for s in dados.pop("interesses_slugs")]
    dados["disponibilidade_rotulo"] = dict(DISPONIBILIDADES).get(dados["disponibilidade"], "")
    dados["formato_rotulo"] = dict(FORMATOS).get(dados["formato"], "")
    itens = [
        ("Informações básicas", bool(dados["nome"] and dados["area"])),
        ("Apresentação", bool(dados["sobre"])),
        ("Habilidades", bool(dados["habilidades"])),
        ("Experiências ou projetos", bool(dados["experiencias"])),
        ("Formação", bool(dados["formacao"])),
        ("Portfólio (opcional)", bool(dados["portfolio"])),
    ]
    dados["completude"] = [{"rotulo": r, "ok": ok} for r, ok in itens]
    obrigatorios = [ok for r, ok in itens if "opcional" not in r]
    dados["completude_pct"] = round(100 * sum(obrigatorios) / len(obrigatorios))
    return dados


def meu_perfil():
    return _perfil(
        id=1, nome="Usuário Exemplo", iniciais="UE", foto="",
        area="Estudante de Sistemas de Informação", local="Cidade – UF",
        sobre="Gosto de projetos que resolvem problemas reais e de trabalhar em equipe. Busco experiência prática em desenvolvimento web.",
        interesses_slugs=["estagios", "projetos", "hackathons"],
        disponibilidade="meio_periodo", formato="remoto",
        habilidades=["Python", "Django", "HTML", "CSS", "Git"],
        experiencias="Monitoria de Programação I (2025).\nProjeto de extensão: site da biblioteca do campus.",
        formacao="",
        certificacoes="",
        email="usuario@example.com", mostrar_email=False,
        portfolio="https://example.com/portfolio", linkedin="", github="https://example.com/usuario",
    )


def outro_perfil(pk):
    if pk != 2:
        return None
    return _perfil(
        id=2, nome="Pessoa Candidata Um", iniciais="P1", foto="",
        area="Estudante de Design", local="Outra Cidade – UF",
        sobre="Interesse em interfaces acessíveis e pesquisa com usuários.",
        interesses_slugs=["projetos", "freelances"],
        disponibilidade="flexivel", formato="hibrido",
        habilidades=["Figma", "UX", "Pesquisa"],
        experiencias="Estágio em design de produto (6 meses).",
        formacao="Design Gráfico — em andamento.",
        certificacoes="Curso de acessibilidade digital (40 h).",
        email="pessoa1@example.com", mostrar_email=True,
        portfolio="", linkedin="https://example.com/pessoa1", github="",
    )
