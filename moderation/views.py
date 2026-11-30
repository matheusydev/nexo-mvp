from django.core.paginator import Paginator
from django.shortcuts import render

from opportunities import mocks as op_mocks

from . import mocks

ABAS = ("usuarios", "oportunidades", "denuncias")
POR_PAGINA = 10


def index(request):
    # Backend: @staff_member_required (ou user_passes_test(is_staff)) e consultas reais.
    aba = request.GET.get("aba", "usuarios")
    if aba not in ABAS:
        aba = "usuarios"
    status = request.GET.get("status", "")
    if aba == "denuncias" and not status:
        status = "pendente"
    tipo = request.GET.get("tipo", "")

    usuarios = mocks.usuarios()
    oportunidades = mocks.oportunidades()
    denuncias = mocks.denuncias()
    totais = {
        "usuarios": len(usuarios),
        "suspensos": sum(u["status"] == "suspenso" for u in usuarios),
        "oportunidades": len(oportunidades),
        "abertas": sum(o["status"] == "aberta" for o in oportunidades),
        "denuncias": len(denuncias),
        "pendentes": sum(d["status"] == "pendente" for d in denuncias),
    }

    listas = {"usuarios": usuarios, "oportunidades": oportunidades, "denuncias": denuncias}
    filtrar_status = status if status != "todos" else ""
    if filtrar_status:
        listas[aba] = [i for i in listas[aba] if i["status"] == filtrar_status]
    if tipo and aba == "usuarios":
        listas["usuarios"] = [u for u in listas["usuarios"] if u["tipo"] == tipo]
    if tipo and aba == "oportunidades":
        listas["oportunidades"] = [o for o in listas["oportunidades"] if o["modalidade"] == tipo]

    paginas = {
        nome: Paginator(lista, POR_PAGINA).get_page(request.GET.get("page") if nome == aba else 1)
        for nome, lista in listas.items()
    }

    return render(request, "moderation/index.html", {
        "aba": aba,
        "status": status,
        "tipo": tipo,
        "paginas": paginas,
        "totais": totais,
        "usuario": op_mocks.USUARIO,
        # Apenas com mocks: mostra o item Administração no menu nesta tela.
        "preview_staff": True,
    })
