from django.contrib.auth import get_user_model, login
from django.contrib.auth.decorators import login_not_required
from django.shortcuts import get_object_or_404, redirect, render

from opportunities.models import CATEGORIAS, Opportunity

from .forms import CadastroForm, ProfileForm

User = get_user_model()


@login_not_required
def cadastro(request):
    if request.user.is_authenticated:
        return redirect("inicio")
    form = CadastroForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        login(request, form.save())
        return redirect("inicio")
    return render(request, "registration/cadastro.html", {"form": form})


def profile(request):
    return render(request, "accounts/profile.html", {"perfil": request.user, "eh_titular": True})


def profile_detail(request, pk):
    if pk == request.user.pk:
        return redirect("accounts:profile")
    perfil = get_object_or_404(User, pk=pk)
    return render(request, "accounts/profile.html", {"perfil": perfil, "eh_titular": False})


def profile_edit(request):
    # Cópia separada: com erro de validação, o cabeçalho e a prévia não mostram dados não salvos.
    instancia = User.objects.get(pk=request.user.pk)
    form = ProfileForm(request.POST or None, request.FILES or None, instance=instancia)
    if request.method == "POST" and form.is_valid():
        form.save()
        return redirect("accounts:profile")
    return render(request, "accounts/profile_form.html", {
        "perfil": request.user,
        "form": form,
        "categorias_interesse": CATEGORIAS,
        "formatos": Opportunity.Format.choices,
        "disponibilidades": User.Availability.choices,
    })
