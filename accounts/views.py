from django.shortcuts import render


def login(request):
    # Backend: substituir por django.contrib.auth.views.LoginView.
    return render(request, "registration/login.html")


def cadastro(request):
    # Backend: tratar POST com o formulário de cadastro (full_name, email,
    # password1, password2), autenticar e redirecionar para a plataforma.
    return render(request, "registration/cadastro.html")
