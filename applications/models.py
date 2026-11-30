from django.conf import settings
from django.db import models


class Application(models.Model):
    class Status(models.TextChoices):
        PENDENTE = "pendente", "Pendente"
        ACEITA = "aceita", "Aceita"
        RECUSADA = "recusada", "Recusada"

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="applications", verbose_name="candidato"
    )
    opportunity = models.ForeignKey(
        "opportunities.Opportunity", on_delete=models.CASCADE, related_name="applications", verbose_name="oportunidade"
    )
    status = models.CharField("situação", max_length=10, choices=Status.choices, default=Status.PENDENTE)
    created_at = models.DateTimeField("enviada em", auto_now_add=True)

    class Meta:
        verbose_name = "candidatura"
        verbose_name_plural = "candidaturas"
        ordering = ["-created_at", "-id"]
        constraints = [
            models.UniqueConstraint(fields=["user", "opportunity"], name="unique_application_per_user"),
        ]

    def __str__(self):
        return f"{self.user} → {self.opportunity}"

    # ---- Nomes lidos pelos templates (applications/activity.html) ----

    @property
    def oportunidade(self):
        return self.opportunity

    @property
    def candidato(self):
        return self.user

    @property
    def enviada_em(self):
        return self.created_at

    @property
    def recebida_em(self):
        return self.created_at
