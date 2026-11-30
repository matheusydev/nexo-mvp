from django.core.paginator import Paginator
from django.shortcuts import render

from opportunities import mocks as op_mocks

from . import mocks

ABAS = ("oportunidades", "candidaturas", "recebidas")
POR_PAGINA = 10


def activity(request):
    # Backend: trocar mocks por consultas do request.user:
    # Opportunity(author=user), Application(user=user), Application(opportunity__author=user).
    aba = request.GET.get("aba", "oportunidades")
    if aba not in ABAS:
        aba = "oportunidades"
    status = request.GET.get("status", "")
    oportunidade_id = request.GET.get("oportunidade", "")

    listas = {
        "oportunidades": mocks.minhas_oportunidades(),
        "candidaturas": mocks.minhas_candidaturas(),
        "recebidas": mocks.candidaturas_recebidas(),
    }
    if oportunidade_id.isdigit():
        listas["recebidas"] = [c for c in listas["recebidas"] if c["oportunidade"]["id"] == int(oportunidade_id)]
    if status:
        listas[aba] = [item for item in listas[aba] if item["status"] == status]

    paginas = {}
    for nome, lista in listas.items():
        numero = request.GET.get("page") if nome == aba else 1
        paginas[nome] = Paginator(lista, POR_PAGINA).get_page(numero)

    filtro_oportunidade = None
    if oportunidade_id.isdigit():
        filtro_oportunidade = op_mocks.oportunidade(int(oportunidade_id))

    return render(request, "applications/activity.html", {
        "aba": aba,
        "status": status,
        "paginas": paginas,
        "filtro_oportunidade": filtro_oportunidade,
        "usuario": op_mocks.USUARIO,
    })
