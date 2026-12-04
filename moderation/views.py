from functools import wraps

from django.contrib.auth import get_user_model
from django.core.exceptions import PermissionDenied
from django.core.paginator import Paginator
from django.db import transaction
from django.db.models import Count
from django.http import HttpResponseBadRequest
from django.shortcuts import render
from django.views.decorators.http import require_POST

from config.navigation import redirect_next
from opportunities.models import Opportunity

from .forms import DismissForm, ReactivateForm, RemoveForm, ReportForm, SuspendForm
from .models import ModerationAction, Report

User = get_user_model()

POR_PAGINA = 10
# Valores aceitos em ?status= e ?tipo= por aba; outro valor é ignorado.
STATUS_POR_ABA = {
    "usuarios": ("ativo", "suspenso"),
    "oportunidades": Opportunity.Status.values,
    "denuncias": (*Report.Status.values, "todos"),
}
TIPOS_POR_ABA = {
    "usuarios": ("usuario", "admin"),
    "oportunidades": Opportunity.Modality.values,
    "denuncias": (),
}


def staff_required(view):
    @wraps(view)
    def wrapper(request, *args, **kwargs):
        if not request.user.is_staff:
            raise PermissionDenied
        return view(request, *args, **kwargs)
    return wrapper


@staff_required
def index(request):
    aba = request.GET.get("aba", "usuarios")
    if aba not in STATUS_POR_ABA:
        aba = "usuarios"
    status = request.GET.get("status", "")
    if status not in STATUS_POR_ABA[aba]:
        status = "pendente" if aba == "denuncias" else ""
    tipo = request.GET.get("tipo", "")
    if tipo not in TIPOS_POR_ABA[aba]:
        tipo = ""

    usuarios = User.objects.order_by("-date_joined", "-id")
    oportunidades = Opportunity.objects.select_related("author").annotate(
        total_denuncias=Count("reports")
    ).order_by("-created_at", "-id")
    denuncias = Report.objects.select_related("opportunity__author", "reporter")
    totais = {
        "usuarios": usuarios.count(),
        "suspensos": usuarios.filter(is_suspended=True).count(),
        "oportunidades": Opportunity.objects.count(),
        "abertas": Opportunity.objects.filter(status=Opportunity.Status.ABERTA).count(),
        "denuncias": denuncias.count(),
        "pendentes": denuncias.filter(status=Report.Status.PENDENTE).count(),
    }

    if aba == "usuarios":
        if status:
            usuarios = usuarios.filter(is_suspended=status == "suspenso")
        if tipo:
            usuarios = usuarios.filter(is_staff=tipo == "admin")
    elif aba == "oportunidades":
        if status:
            oportunidades = oportunidades.filter(status=status)
        if tipo:
            oportunidades = oportunidades.filter(modality=tipo)
    elif status != "todos":
        denuncias = denuncias.filter(status=status)

    listas = {"usuarios": usuarios, "oportunidades": oportunidades, "denuncias": denuncias}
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
    })


@require_POST
def report(request):
    """Denúncia feita por qualquer usuário (modal em feed e detalhes)."""
    form = ReportForm(request.POST)
    if not form.is_valid():
        return HttpResponseBadRequest("Denúncia inválida.")
    form.instance.reporter = request.user
    denuncia = form.save()
    return redirect_next(request, denuncia.opportunity.get_absolute_url())


def _voltar(request):
    return redirect_next(request, "moderation:index")


def _resolver(denuncias):
    denuncias.filter(status=Report.Status.PENDENTE).update(status=Report.Status.RESOLVIDA)


@require_POST
@staff_required
def suspend(request):
    form = SuspendForm(request.POST)
    if not form.is_valid():
        return HttpResponseBadRequest("Suspensão inválida.")
    usuario, denuncia = form.cleaned_data["user"], form.cleaned_data["report"]
    with transaction.atomic():
        usuario.is_suspended = True
        usuario.save(update_fields=["is_suspended"])
        if denuncia:
            _resolver(Report.objects.filter(pk=denuncia.pk))
        ModerationAction.objects.create(kind=ModerationAction.Kind.SUSPEND, staff=request.user, user=usuario,
                                        report=denuncia, reason=form.cleaned_data["reason"])
    return _voltar(request)


@require_POST
@staff_required
def reactivate(request):
    form = ReactivateForm(request.POST)
    if not form.is_valid():
        return HttpResponseBadRequest("Reativação inválida.")
    usuario = form.cleaned_data["user"]
    with transaction.atomic():
        usuario.is_suspended = False
        usuario.save(update_fields=["is_suspended"])
        ModerationAction.objects.create(kind=ModerationAction.Kind.REACTIVATE, staff=request.user, user=usuario)
    return _voltar(request)


@require_POST
@staff_required
def remove(request):
    form = RemoveForm(request.POST)
    if not form.is_valid():
        return HttpResponseBadRequest("Remoção inválida.")
    oportunidade = form.cleaned_data["opportunity"]
    with transaction.atomic():
        # Todas as denúncias pendentes da publicação ficam resolvidas, não só a que originou a ação.
        _resolver(oportunidade.reports.all())
        ModerationAction.objects.create(
            kind=ModerationAction.Kind.REMOVE, staff=request.user, user=oportunidade.author,
            opportunity_title=oportunidade.title, report=form.cleaned_data["report"],
            reason=form.cleaned_data["reason"],
        )
        oportunidade.delete()
    return _voltar(request)


@require_POST
@staff_required
def dismiss(request):
    form = DismissForm(request.POST)
    if not form.is_valid():
        return HttpResponseBadRequest("Denúncia inválida.")
    denuncia = form.cleaned_data["report"]
    with transaction.atomic():
        _resolver(Report.objects.filter(pk=denuncia.pk))
        ModerationAction.objects.create(kind=ModerationAction.Kind.DISMISS, staff=request.user, report=denuncia)
    return _voltar(request)
