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
