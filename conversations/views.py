from datetime import timedelta

from django.core.exceptions import PermissionDenied
from django.db.models import Count, F, OuterRef, Q, Subquery
from django.db.models.functions import Coalesce
from django.http import Http404
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.utils.dateformat import format as formatar

from .forms import MessageForm
from .models import Conversation, Message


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


def _do_usuario(user):
    return Conversation.objects.of_user(user).select_related(
        "application__user", "application__opportunity__author"
    )


def _lista(user):
    """Conversas do usuário, da última mensagem mais recente para a mais antiga."""
    ultima = Message.objects.filter(conversation=OuterRef("pk")).order_by("-created_at", "-id")
    conversas = list(_do_usuario(user).annotate(
        ultima_mensagem=Subquery(ultima.values("body")[:1]),
        ultima_em=Coalesce(Subquery(ultima.values("created_at")[:1]), F("created_at")),
        nao_lidas=Count("messages", filter=Q(messages__read_at__isnull=True) & ~Q(messages__sender=user)),
    ).order_by("-ultima_em", "-id"))
    for c in conversas:
        c.contato = c.other_participant(user)
        c.quando = _rotulo_lista(c.ultima_em)
    return conversas


def _mensagens(conversa, user):
    """Marca como lidas as recebidas (o usuário está vendo a conversa) e prepara a lista para o template."""
    conversa.messages.filter(read_at__isnull=True).exclude(sender=user).update(read_at=timezone.now())
    mensagens = list(conversa.messages.all())
    for m in mensagens:
        m.minha = m.sender_id == user.pk
        m.dia = _rotulo_dia(m.created_at)
    return mensagens


def _render(request, pk, form=None, status=200):
    conversas = _lista(request.user)
    if pk is None:
        # Sem conversa escolhida, abre a mais recente (como no mockup).
        conversa = conversas[0] if conversas else None
    else:
        conversa = next((c for c in conversas if c.pk == pk), None)
        if conversa is None:
            raise Http404
    if conversa is not None:
        conversa.mensagens = _mensagens(conversa, request.user)
        conversa.nao_lidas = 0
    return render(request, "conversations/inbox.html", {
        "conversas": conversas,
        "conversa": conversa,
        "form": form,
        "aberta_no_mobile": pk is not None,
    }, status=status)


def inbox(request):
    return _render(request, None)


def detail(request, pk):
    if request.method != "POST":
        return _render(request, pk)
    conversa = get_object_or_404(_do_usuario(request.user), pk=pk)
    if not conversa.is_active:
        raise PermissionDenied
    form = MessageForm(request.POST)
    if not form.is_valid():
        return _render(request, pk, form, status=400)
    form.instance.conversation = conversa
    form.instance.sender = request.user
    form.save()
    return redirect("conversations:detail", pk=conversa.pk)


def messages(request, pk):
    """Consulta periódica do mensagens.js: devolve só os <li> da conversa."""
    conversa = get_object_or_404(_do_usuario(request.user), pk=pk)
    return render(request, "conversations/_mensagens.html", {
        "mensagens": _mensagens(conversa, request.user),
        "contato": conversa.other_participant(request.user),
    })
