from django.http import Http404
from django.shortcuts import render

from . import mocks


def feed(request):
    # Backend: trocar mocks por consultas (Opportunity, Application) e request.user.
    categoria = request.GET.get("categoria", "")
    busca = request.GET.get("q", "").strip()
    itens = mocks.oportunidades()
    if categoria:
        itens = [o for o in itens if o["categoria"]["slug"] == categoria]
    if busca:
        termo = busca.casefold()
        itens = [o for o in itens if termo in (o["titulo"] + " " + o["descricao"]).casefold()]
    return render(request, "opportunities/feed.html", {
        "oportunidades": itens,
        "categorias": mocks.CATEGORIAS,
        "categoria_atual": categoria,
        "busca": busca,
        "usuario": mocks.USUARIO,
        "atividades": mocks.atividade_recente(),
    })


def detail(request, pk):
    # Backend: get_object_or_404(Opportunity, pk=pk); eh_autor = author == request.user;
    # ja_candidatou = Application existe para (request.user, oportunidade).
    oportunidade = mocks.oportunidade(pk)
    if oportunidade is None:
        raise Http404
    # Apenas para pré-visualização dos estados com mocks: ?visao=autor ou ?visao=candidato.
    visao = request.GET.get("visao", "")
    return render(request, "opportunities/detail.html", {
        "oportunidade": oportunidade,
        "eh_autor": visao == "autor",
        "ja_candidatou": visao == "candidato",
        "usuario": mocks.USUARIO,
    })


def _form_de(oportunidade):
    """Converte o mock no formato lido pelo template (form.<campo>.value)."""
    o = oportunidade
    valores = {
        "modality": o["modalidade"],
        "title": o["titulo"],
        "category": o["categoria"]["slug"],
        "format": o.get("formato", "").lower().replace("í", "i"),
        "duration": o.get("duracao", ""),
        "slots": o.get("vagas_abertas", ""),
        "link": o.get("link", ""),
        "deadline": o["prazo"].isoformat() if o.get("prazo") else "",
        "description": o["descricao"],
        "skills": ", ".join(o["habilidades"]),
    }
    return {campo: {"value": valor} for campo, valor in valores.items()}


def create(request):
    # Backend: OpportunityForm; em POST válido, salvar com author=request.user
    # e redirecionar para os detalhes.
    tipo = request.GET.get("tipo", "")
    return render(request, "opportunities/form.html", {
        "modo": "criar",
        "form": {"modality": {"value": tipo if tipo in ("divulgacao", "recrutamento") else "divulgacao"}},
        "categorias": mocks.CATEGORIAS,
        "usuario": mocks.USUARIO,
    })


def edit(request, pk):
    # Backend: get_object_or_404 + só o autor; OpportunityForm(instance=...).
    oportunidade = mocks.oportunidade(pk)
    if oportunidade is None:
        raise Http404
    return render(request, "opportunities/form.html", {
        "modo": "editar",
        "oportunidade": oportunidade,
        "form": _form_de(oportunidade),
        "categorias": mocks.CATEGORIAS,
        "usuario": mocks.USUARIO,
    })
