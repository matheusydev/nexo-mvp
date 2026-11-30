from django.conf import settings
from django.db import models
from django.db.models import Q
from django.db.models.signals import post_save
from django.dispatch import receiver

from applications.models import Application
from opportunities.models import Opportunity


class ConversationQuerySet(models.QuerySet):
    def of_user(self, user):
        """Conversas em que o usuário participa: como candidato ou como autor da oportunidade."""
        return self.filter(Q(application__user=user) | Q(application__opportunity__author=user))


class Conversation(models.Model):
    """Chat individual entre o candidato e o autor da oportunidade (1 por candidatura)."""

    application = models.OneToOneField(
        Application, on_delete=models.CASCADE, related_name="conversation", verbose_name="candidatura"
    )
    created_at = models.DateTimeField("criada em", auto_now_add=True)

    objects = ConversationQuerySet.as_manager()

    class Meta:
        verbose_name = "conversa"
        verbose_name_plural = "conversas"

    def __str__(self):
        return f"Conversa sobre {self.application}"

    @property
    def candidate(self):
        return self.application.user

    @property
    def author(self):
        return self.application.opportunity.author

    def has_participant(self, user):
        return user.pk in (self.application.user_id, self.application.opportunity.author_id)

    def other_participant(self, user):
        return self.author if user.pk == self.application.user_id else self.candidate

    @property
    def is_active(self):
        """Envio bloqueado quando a candidatura foi recusada ou a oportunidade encerrada."""
        return (self.application.status != Application.Status.RECUSADA
                and self.application.opportunity.status == Opportunity.Status.ABERTA)

    # ---- Nomes lidos pelos templates (conversations/inbox.html) ----

    @property
    def oportunidade(self):
        return self.application.opportunity

    @property
    def ativa(self):
        return self.is_active


class Message(models.Model):
    conversation = models.ForeignKey(
        Conversation, on_delete=models.CASCADE, related_name="messages", verbose_name="conversa"
    )
    sender = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="messages_sent", verbose_name="remetente"
    )
    body = models.TextField("mensagem", max_length=2000)
    created_at = models.DateTimeField("enviada em", auto_now_add=True)
    # Alimenta o contador de não lidas de quem recebeu.
    read_at = models.DateTimeField("lida em", null=True, blank=True)

    class Meta:
        verbose_name = "mensagem"
        verbose_name_plural = "mensagens"
        ordering = ["created_at", "id"]

    def __str__(self):
        return self.body[:50]

    # ---- Nomes lidos pelos templates (conversations/_mensagens.html) ----

    @property
    def texto(self):
        return self.body

    @property
    def enviada_em(self):
        return self.created_at


@receiver(post_save, sender=Application)
def create_conversation(sender, instance, created, raw=False, **kwargs):
    """Toda candidatura tem a sua conversa, qualquer que seja o caminho de criação."""
    if created and not raw:
        Conversation.objects.create(application=instance)
