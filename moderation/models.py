from django.conf import settings
from django.db import models

from opportunities.models import Opportunity


class Report(models.Model):
    class Status(models.TextChoices):
        PENDENTE = "pendente", "Pendente"
        RESOLVIDA = "resolvida", "Resolvida"

    # SET_NULL + cópia do título: a denúncia continua no histórico depois que a publicação é removida.
    opportunity = models.ForeignKey(
        Opportunity, on_delete=models.SET_NULL, null=True, related_name="reports", verbose_name="oportunidade"
    )
    opportunity_title = models.CharField("título da oportunidade", max_length=120)
    reporter = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="reports_made", verbose_name="denunciante"
    )
    reason = models.TextField("motivo", max_length=500)
    status = models.CharField("situação", max_length=10, choices=Status.choices, default=Status.PENDENTE)
    created_at = models.DateTimeField("enviada em", auto_now_add=True)

    class Meta:
        verbose_name = "denúncia"
        verbose_name_plural = "denúncias"
        ordering = ["-created_at", "-id"]

    def __str__(self):
        return f"Denúncia de {self.reporter} sobre {self.opportunity_title}"

    def save(self, *args, **kwargs):
        if self.opportunity is not None:
            self.opportunity_title = self.opportunity.title
        super().save(*args, **kwargs)

    # ---- Nomes lidos pelos templates (moderation/index.html) ----

    @property
    def oportunidade(self):
        return self.opportunity

    @property
    def titulo(self):
        return self.opportunity.title if self.opportunity else self.opportunity_title

    @property
    def denunciante(self):
        return self.reporter

    @property
    def motivo(self):
        return self.reason

    @property
    def data(self):
        return self.created_at


class ModerationAction(models.Model):
    """Histórico das ações da administração, com o motivo informado nos modais."""

    class Kind(models.TextChoices):
        SUSPEND = "suspend", "Suspensão"
        REACTIVATE = "reactivate", "Reativação"
        REMOVE = "remove", "Remoção de publicação"
        DISMISS = "dismiss", "Denúncia descartada"

    kind = models.CharField("ação", max_length=10, choices=Kind.choices)
    staff = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, related_name="+", verbose_name="administrador"
    )
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True, related_name="+",
        verbose_name="usuário afetado",
    )
    opportunity_title = models.CharField("oportunidade removida", max_length=120, blank=True)
    report = models.ForeignKey(
        Report, on_delete=models.SET_NULL, null=True, blank=True, related_name="actions", verbose_name="denúncia"
    )
    reason = models.TextField("motivo", max_length=500, blank=True)
    created_at = models.DateTimeField("em", auto_now_add=True)

    class Meta:
        verbose_name = "ação de moderação"
        verbose_name_plural = "ações de moderação"
        ordering = ["-created_at", "-id"]

    def __str__(self):
        return f"{self.get_kind_display()} por {self.staff}"
