from datetime import timedelta

from django.http import Http404
from django.shortcuts import render
from django.utils import timezone
from django.utils.dateformat import format as formatar

from opportunities import mocks as op_mocks

from . import mocks


def _rotulo_dia(momento):
    hoje = timezone.localdate()
    dia = timezone.localtime(momento).date()
    if dia == hoje:
        return "Hoje"
    if dia == hoje - timedelta(days=1):
        return "Ontem"
    return formatar(dia, "j \\d\\e F").lower()


def _rotulo_lista(momento):
    rotulo = _rotulo_dia(momento)
    if rotulo == "Hoje":
        return formatar(timezone.localtime(momento), "H:i")
    if rotulo == "Ontem":
        return rotulo
    return formatar(timezone.localtime(momento), "j \\d\\e M").lower() + "."


def _preparar(conversa):
    for mensagem in conversa["mensagens"]:
        mensagem["dia"] = _rotulo_dia(mensagem["enviada_em"])
    ultima = conversa["mensagens"][-1]
    conversa["ultima_mensagem"] = ultima["texto"]
    conversa["quando"] = _rotulo_lista(ultima["enviada_em"])
    return conversa


def _render(request, atual):
    # Backend: Conversation.filter(participante=request.user), ordenadas pela última mensagem;
    # nao_lidas por usuário; ativa = candidatura aceita/pendente e oportunidade aberta.
    lista = [_preparar(c) for c in mocks.conversas()]
    conversa = next((c for c in lista if c["id"] == atual), None) if atual else (lista[0] if lista else None)
    if atual and conversa is None:
        raise Http404
    return render(request, "conversations/inbox.html", {
        "conversas": lista,
        "conversa": conversa,
        "aberta_no_mobile": bool(atual),
        "usuario": op_mocks.USUARIO,
    })


def inbox(request):
    return _render(request, None)


def detail(request, pk):
    # Backend: em POST, validar `body`, criar Message e redirecionar (PRG);
    # marcar como lidas as mensagens recebidas ao abrir.
    return _render(request, pk)
