from django.core.exceptions import PermissionDenied
from django.db.models import Q
from django.http import Http404
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from applications.models import Application
from config.navigation import redirect_next

from .forms import OpportunityForm
from .models import CATEGORIAS, Opportunity

ATIVIDADE = {
    Application.Status.PENDENTE: ("enviada", "Candidatura enviada"),
    Application.Status.ACEITA: ("aceita", "Candidatura aceita"),
    Application.Status.RECUSADA: ("recusada", "Candidatura recusada"),
}


def _atividade_recente(user):
    candidaturas = user.applications.select_related("opportunity")[:3]
    return [
        {"tipo": ATIVIDADE[c.status][0], "titulo": ATIVIDADE[c.status][1], "detalhe": c.opportunity.title,
         "quando": c.created_at}
        for c in candidaturas
    ]


def feed(request):
    categoria = request.GET.get("categoria", "")
    busca = request.GET.get("q", "").strip()
    # Meta.ordering não vale para consultas agregadas (with_accepted_count): ordem explícita.
    oportunidades = Opportunity.objects.select_related("author").with_accepted_count().order_by("-created_at", "-id")
    if categoria:
        oportunidades = oportunidades.filter(category=categoria)
    if busca:
        oportunidades = oportunidades.filter(
            Q(title__icontains=busca) | Q(description__icontains=busca) | Q(author__full_name__icontains=busca)
        )
    return render(request, "opportunities/feed.html", {
        "oportunidades": oportunidades,
        "categorias": CATEGORIAS,
        "categoria_atual": categoria,
        "busca": busca,
        "atividades": _atividade_recente(request.user),
    })


def detail(request, pk):
    oportunidade = get_object_or_404(Opportunity.objects.select_related("author").with_accepted_count(), pk=pk)
    eh_autor = oportunidade.author_id == request.user.pk
    return render(request, "opportunities/detail.html", {
        "oportunidade": oportunidade,
        "eh_autor": eh_autor,
        "ja_candidatou": not eh_autor and oportunidade.applications.filter(user=request.user).exists(),
    })


def _do_autor(request, pk):
    oportunidade = get_object_or_404(Opportunity, pk=pk)
    if oportunidade.author_id != request.user.pk:
        raise PermissionDenied
    return oportunidade


def _render_form(request, form, modo, oportunidade=None):
    return render(request, "opportunities/form.html", {
        "modo": modo,
        "oportunidade": oportunidade,
        "form": form,
        "categorias": CATEGORIAS,
    })


def create(request):
    if request.method == "POST":
        form = OpportunityForm(request.POST)
        if form.is_valid():
            form.instance.author = request.user
            return redirect(form.save())
    else:
        tipo = request.GET.get("tipo", "")
        form = OpportunityForm(initial={"modality": tipo if tipo in Opportunity.Modality.values else None})
    return _render_form(request, form, "criar")


def edit(request, pk):
    oportunidade = _do_autor(request, pk)
    form = OpportunityForm(request.POST or None, instance=oportunidade)
    if request.method == "POST" and form.is_valid():
        return redirect(form.save())
    return _render_form(request, form, "editar", oportunidade)


def _oportunidade_do_post(request):
    pk = request.POST.get("opportunity", "")
    if not pk.isdigit():
        raise Http404
    return _do_autor(request, int(pk))


@require_POST
def close(request):
    oportunidade = _oportunidade_do_post(request)
    if oportunidade.is_open:
        oportunidade.status = Opportunity.Status.ENCERRADA
        oportunidade.save(update_fields=["status"])
    return redirect_next(request, oportunidade.get_absolute_url())


@require_POST
def delete(request):
    _oportunidade_do_post(request).delete()
    return redirect("applications:activity")
