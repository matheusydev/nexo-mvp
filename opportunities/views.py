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
