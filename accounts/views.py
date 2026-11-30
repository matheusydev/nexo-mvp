from django.shortcuts import render


def login(request):
    # Backend: substituir por django.contrib.auth.views.LoginView.
    return render(request, "registration/login.html")


def cadastro(request):
    # Backend: tratar POST com o formulário de cadastro (full_name, email,
    # password1, password2), autenticar e redirecionar para a plataforma.
    return render(request, "registration/cadastro.html")


# ---------- Perfil ----------
from django.http import Http404  # noqa: E402

from opportunities.mocks import CATEGORIAS, USUARIO  # noqa: E402

from . import mocks  # noqa: E402


def profile(request):
    # Backend: perfil de request.user (@login_required).
    return render(request, "accounts/profile.html", {
        "perfil": mocks.meu_perfil(), "eh_titular": True, "usuario": USUARIO,
    })


def profile_detail(request, pk):
    # Backend: get_object_or_404(User, pk=pk); se for o próprio usuário, redirecionar para /perfil/.
    perfil = mocks.outro_perfil(pk)
    if perfil is None:
        raise Http404
    return render(request, "accounts/profile.html", {
        "perfil": perfil, "eh_titular": False, "usuario": USUARIO,
    })


def profile_edit(request):
    # Backend: ProfileForm(instance=request.user.profile, files=request.FILES); POST válido → redirect para /perfil/.
    p = mocks.meu_perfil()
    valores = {
        "full_name": p["nome"], "headline": p["area"], "location": p["local"], "bio": p["sobre"],
        "interests": [c["slug"] for c in p["interesses"]], "availability": p["disponibilidade"],
        "work_format": p["formato"], "skills": ", ".join(p["habilidades"]),
        "experience": p["experiencias"], "education": p["formacao"], "certifications": p["certificacoes"],
        "portfolio_url": p["portfolio"], "linkedin_url": p["linkedin"], "github_url": p["github"],
        "show_email": p["mostrar_email"],
    }
    return render(request, "accounts/profile_form.html", {
        "perfil": p,
        "form": {campo: {"value": valor} for campo, valor in valores.items()},
        "categorias_interesse": CATEGORIAS,
        "formatos": mocks.FORMATOS,
        "disponibilidades": mocks.DISPONIBILIDADES,
        "usuario": USUARIO,
    })
