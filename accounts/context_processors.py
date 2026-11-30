def usuario(request):
    """`usuario` lido pelo cabeçalho, pelo feed (perfil_progresso) e pela prévia de Criar oportunidade."""
    return {"usuario": request.user}
