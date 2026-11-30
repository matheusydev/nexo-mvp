from django.core.exceptions import PermissionDenied
from django.core.paginator import Paginator
from django.db import transaction
from django.db.models import Count, Prefetch
from django.http import Http404
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.views.decorators.http import require_POST

from config.navigation import redirect_next
from opportunities.models import Opportunity

from .models import Application

POR_PAGINA = 10
# Status aceitos no filtro de cada aba; outro valor é ignorado.
STATUS_POR_ABA = {
    "oportunidades": Opportunity.Status.values,
    "candidaturas": Application.Status.values,
    "recebidas": Application.Status.values,
}


def activity(request):
    aba = request.GET.get("aba", "oportunidades")
    if aba not in STATUS_POR_ABA:
        aba = "oportunidades"
    status = request.GET.get("status", "")
    if status not in STATUS_POR_ABA[aba]:
        status = ""
    oportunidade_id = request.GET.get("oportunidade", "")

    listas = {
        # Meta.ordering não vale para consultas agregadas (annotate com Count): ordem explícita.
        "oportunidades": request.user.opportunities.with_accepted_count().annotate(
            total_candidatos=Count("applications")
        ).order_by("-created_at", "-id"),
        "candidaturas": request.user.applications.select_related("opportunity__author", "conversation"),
        "recebidas": Application.objects.filter(opportunity__author=request.user).select_related(
            "user", "conversation"
        ).prefetch_related(Prefetch("opportunity", queryset=Opportunity.objects.with_accepted_count())),
    }
    filtro_oportunidade = None
    if oportunidade_id.isdigit():
        filtro_oportunidade = get_object_or_404(request.user.opportunities, pk=oportunidade_id)
        listas["recebidas"] = listas["recebidas"].filter(opportunity=filtro_oportunidade)
    if status:
        listas[aba] = listas[aba].filter(status=status)

    paginas = {
        nome: Paginator(lista, POR_PAGINA).get_page(request.GET.get("page") if nome == aba else 1)
        for nome, lista in listas.items()
    }

    return render(request, "applications/activity.html", {
        "aba": aba,
        "status": status,
        "paginas": paginas,
        "filtro_oportunidade": filtro_oportunidade,
    })


def _id_do_post(request, campo):
    valor = request.POST.get(campo, "")
    if not valor.isdigit():
        raise Http404
    return int(valor)


@require_POST
def apply(request):
    oportunidade = get_object_or_404(Opportunity, pk=_id_do_post(request, "opportunity"))
    if oportunidade.author_id == request.user.pk or not oportunidade.is_recruitment or not oportunidade.is_open:
        raise PermissionDenied
    # get_or_create já trata o envio duplicado em paralelo; a conversa nasce junto (conversations.models).
    Application.objects.get_or_create(user=request.user, opportunity=oportunidade)
    return redirect(oportunidade)


@require_POST
def decide(request):
    decisao = request.POST.get("decision")
    if decisao not in ("accept", "reject"):
        raise Http404
    pk = _id_do_post(request, "application")
    with transaction.atomic():
        candidatura = get_object_or_404(Application.objects.select_related("opportunity"), pk=pk)
        if candidatura.opportunity.author_id != request.user.pk:
            raise PermissionDenied
        # Trava a oportunidade para que dois aceites simultâneos não passem do limite de vagas;
        # a candidatura é relida depois da trava para não decidir sobre um status antigo.
        oportunidade = Opportunity.objects.select_for_update().get(pk=candidatura.opportunity_id)
        candidatura.refresh_from_db(fields=["status"])
        if candidatura.status != Application.Status.PENDENTE:
            pass  # Formulário desatualizado: a candidatura já foi avaliada.
        elif decisao == "reject":
            candidatura.status = Application.Status.RECUSADA
            candidatura.save(update_fields=["status"])
        elif oportunidade.is_open and oportunidade.vagas_abertas > 0:
            candidatura.status = Application.Status.ACEITA
            candidatura.save(update_fields=["status"])
    return redirect_next(request, reverse("applications:activity") + "?aba=recebidas")
