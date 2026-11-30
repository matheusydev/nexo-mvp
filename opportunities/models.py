from django.conf import settings
from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models
from django.db.models import Count, Q
from django.urls import reverse
from django.utils.functional import cached_property

from applications.models import Application


class Category(models.TextChoices):
    VAGAS = "vagas", "Vagas"
    ESTAGIOS = "estagios", "Estágios"
    FREELANCES = "freelances", "Freelances"
    EDITAIS = "editais", "Editais"
    HACKATHONS = "hackathons", "Hackathons"
    PROJETOS = "projetos", "Projetos"


_ICONES = {
    Category.VAGAS: "maleta",
    Category.ESTAGIOS: "estagio",
    Category.FREELANCES: "freelance",
    Category.EDITAIS: "edital",
    Category.HACKATHONS: "hackathon",
    Category.PROJETOS: "projeto",
}

# Formato lido pelos templates (filtro do feed, formulário e chip de categoria).
CATEGORIAS = [{"slug": c.value, "nome": c.label, "icone": _ICONES[c]} for c in Category]
_CATEGORIA_POR_SLUG = {c["slug"]: c for c in CATEGORIAS}


class OpportunityQuerySet(models.QuerySet):
    def with_accepted_count(self):
        """Evita uma consulta por cartão ao ler vagas_abertas/integrantes."""
        return self.annotate(
            accepted_count=Count("applications", filter=Q(applications__status=Application.Status.ACEITA))
        )


class Opportunity(models.Model):
    class Modality(models.TextChoices):
        DIVULGACAO = "divulgacao", "Divulgação"
        RECRUTAMENTO = "recrutamento", "Recrutamento"

    class Format(models.TextChoices):
        REMOTO = "remoto", "Remoto"
        PRESENCIAL = "presencial", "Presencial"
        HIBRIDO = "hibrido", "Híbrido"

    class Status(models.TextChoices):
        ABERTA = "aberta", "Aberta"
        ENCERRADA = "encerrada", "Encerrada"

    MAX_SKILLS = 10

    author = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="opportunities", verbose_name="autor"
    )
    modality = models.CharField("tipo de publicação", max_length=12, choices=Modality.choices)
    title = models.CharField("título", max_length=120)
    category = models.CharField("categoria", max_length=12, choices=Category.choices)
    format = models.CharField("formato", max_length=10, choices=Format.choices)
    duration = models.CharField("duração", max_length=40, blank=True)
    # Obrigatórios conforme a modalidade; a regra fica no OpportunityForm.
    deadline = models.DateField("inscrições até", null=True, blank=True)
    link = models.URLField("link para participação", blank=True)
    slots = models.PositiveIntegerField(
        "vagas", null=True, blank=True, validators=[MinValueValidator(1), MaxValueValidator(99)]
    )
    description = models.TextField("descrição", max_length=2000)
    skills = models.JSONField("habilidades", default=list, blank=True)
    status = models.CharField("situação", max_length=10, choices=Status.choices, default=Status.ABERTA)
    created_at = models.DateTimeField("publicada em", auto_now_add=True)

    objects = OpportunityQuerySet.as_manager()

    class Meta:
        verbose_name = "oportunidade"
        verbose_name_plural = "oportunidades"
        ordering = ["-created_at", "-id"]

    def __str__(self):
        return self.title

    def get_absolute_url(self):
        return reverse("opportunities:detail", args=[self.pk])

    @property
    def is_recruitment(self):
        return self.modality == self.Modality.RECRUTAMENTO

    @property
    def is_open(self):
        return self.status == self.Status.ABERTA

    @cached_property
    def accepted_count(self):
        # Substituído pela anotação de with_accepted_count() quando ela é usada.
        return self.applications.filter(status=Application.Status.ACEITA).count()

    # ---- Nomes lidos pelos templates (opportunity_card.html, detail.html) ----

    @property
    def autor(self):
        return self.author

    @property
    def modalidade(self):
        return self.modality

    @property
    def titulo(self):
        return self.title

    @property
    def descricao(self):
        return self.description

    @property
    def categoria(self):
        return _CATEGORIA_POR_SLUG[self.category]

    @property
    def habilidades(self):
        return self.skills

    @property
    def formato(self):
        return self.get_format_display()

    @property
    def duracao(self):
        return self.duration

    @property
    def prazo(self):
        return self.deadline

    @property
    def publicado_em(self):
        return self.created_at

    @property
    def vagas_abertas(self):
        return max((self.slots or 0) - self.accepted_count, 0)

    @property
    def integrantes(self):
        # O autor conta como integrante da equipe.
        return 1 + self.accepted_count

    @property
    def total_integrantes(self):
        return 1 + (self.slots or 0)
