from django.contrib.auth.models import AbstractBaseUser, BaseUserManager, PermissionsMixin
from django.db import models
from django.urls import reverse
from django.utils import timezone

from opportunities.models import CATEGORIAS, Opportunity

_CATEGORIA_POR_SLUG = {c["slug"]: c for c in CATEGORIAS}


class UserManager(BaseUserManager):
    use_in_migrations = True

    @classmethod
    def normalize_email(cls, email):
        # E-mail é o login: guardado sempre em minúsculas para ser único sem distinção de caixa.
        return (email or "").strip().lower()

    def get_by_natural_key(self, email):
        return self.get(email__iexact=email)

    def _create_user(self, email, password, **extra_fields):
        if not email:
            raise ValueError("O e-mail é obrigatório.")
        user = self.model(email=self.normalize_email(email), **extra_fields)
        user.set_password(password)
        user.save(using=self._db)
        return user

    def create_user(self, email, password=None, **extra_fields):
        extra_fields.setdefault("is_staff", False)
        extra_fields.setdefault("is_superuser", False)
        return self._create_user(email, password, **extra_fields)

    def create_superuser(self, email, password=None, **extra_fields):
        extra_fields.setdefault("is_staff", True)
        extra_fields.setdefault("is_superuser", True)
        if not extra_fields["is_staff"] or not extra_fields["is_superuser"]:
            raise ValueError("Superusuário precisa de is_staff=True e is_superuser=True.")
        return self._create_user(email, password, **extra_fields)


class User(AbstractBaseUser, PermissionsMixin):
    email = models.EmailField("e-mail", unique=True)
    full_name = models.CharField("nome completo", max_length=150)
    is_staff = models.BooleanField("administrador", default=False)
    is_active = models.BooleanField("ativo", default=True)
    # RF17: suspenso não entra; o backend de autenticação também derruba sessões já abertas.
    is_suspended = models.BooleanField("suspenso", default=False)
    date_joined = models.DateTimeField("cadastrado em", default=timezone.now)

    # ---- Perfil (RF09). Todos opcionais no cadastro; a área é obrigatória no formulário de perfil. ----

    class Availability(models.TextChoices):
        INTEGRAL = "integral", "Tempo integral"
        MEIO_PERIODO = "meio_periodo", "Meio período"
        FLEXIVEL = "flexivel", "Horários flexíveis"

    MAX_SKILLS = 15

    photo = models.ImageField("foto", upload_to="perfis/", blank=True)
    headline = models.CharField("área", max_length=80, blank=True)
    location = models.CharField("localização", max_length=80, blank=True)
    bio = models.TextField("sobre mim", max_length=600, blank=True)
    interests = models.JSONField("interesses", default=list, blank=True)
    availability = models.CharField("disponibilidade", max_length=12, choices=Availability.choices, blank=True)
    work_format = models.CharField("formato preferido", max_length=10, choices=Opportunity.Format.choices, blank=True)
    skills = models.JSONField("habilidades", default=list, blank=True)
    experience = models.TextField("experiências e projetos", max_length=1500, blank=True)
    education = models.TextField("formação", max_length=800, blank=True)
    certifications = models.TextField("certificações", max_length=800, blank=True)
    portfolio_url = models.URLField("portfólio", blank=True)
    linkedin_url = models.URLField("LinkedIn", blank=True)
    github_url = models.URLField("GitHub", blank=True)
    # RNF05: o e-mail só aparece para outros usuários quando verdadeiro.
    show_email = models.BooleanField("mostrar e-mail no perfil", default=False)

    objects = UserManager()

    USERNAME_FIELD = "email"
    EMAIL_FIELD = "email"
    REQUIRED_FIELDS = ["full_name"]

    class Meta:
        verbose_name = "usuário"
        verbose_name_plural = "usuários"

    def __str__(self):
        return self.full_name or self.email

    def clean(self):
        super().clean()
        self.email = UserManager.normalize_email(self.email)

    def get_full_name(self):
        return self.full_name

    def get_short_name(self):
        return self.full_name.split(" ", 1)[0] if self.full_name else self.email

    # ---- Nomes lidos pelos templates (autor dos cartões, cabeçalho) ----

    @property
    def nome(self):
        return self.full_name

    @property
    def iniciais(self):
        partes = self.full_name.split()
        if not partes:
            return self.email[:1].upper()
        return (partes[0][0] + (partes[-1][0] if len(partes) > 1 else "")).upper()

    @property
    def foto(self):
        return self.photo.url if self.photo else ""

    @property
    def area(self):
        return self.headline

    @property
    def local(self):
        return self.location

    @property
    def sobre(self):
        return self.bio

    @property
    def interesses(self):
        return [_CATEGORIA_POR_SLUG[slug] for slug in self.interests if slug in _CATEGORIA_POR_SLUG]

    @property
    def disponibilidade_rotulo(self):
        return self.get_availability_display()

    @property
    def formato_rotulo(self):
        return self.get_work_format_display()

    @property
    def habilidades(self):
        return self.skills

    @property
    def experiencias(self):
        return self.experience

    @property
    def formacao(self):
        return self.education

    @property
    def certificacoes(self):
        return self.certifications

    @property
    def mostrar_email(self):
        return self.show_email

    @property
    def portfolio(self):
        return self.portfolio_url

    @property
    def linkedin(self):
        return self.linkedin_url

    @property
    def github(self):
        return self.github_url

    @property
    def completude(self):
        return [
            {"rotulo": "Informações básicas", "ok": bool(self.full_name and self.headline), "obrigatorio": True},
            {"rotulo": "Apresentação", "ok": bool(self.bio), "obrigatorio": True},
            {"rotulo": "Habilidades", "ok": bool(self.skills), "obrigatorio": True},
            {"rotulo": "Experiências ou projetos", "ok": bool(self.experience), "obrigatorio": True},
            {"rotulo": "Formação", "ok": bool(self.education), "obrigatorio": True},
            {"rotulo": "Portfólio (opcional)", "ok": bool(self.portfolio_url), "obrigatorio": False},
        ]

    @property
    def completude_pct(self):
        obrigatorios = [item["ok"] for item in self.completude if item["obrigatorio"]]
        return round(100 * sum(obrigatorios) / len(obrigatorios))

    @property
    def perfil_progresso(self):
        # Barra "Complete seu perfil" do feed: mesmo cálculo da tela de perfil.
        return self.completude_pct

    # ---- Nomes lidos por moderation/index.html ----

    @property
    def tipo(self):
        return "admin" if self.is_staff else "usuario"

    @property
    def status(self):
        return "suspenso" if self.is_suspended else "ativo"

    @property
    def cadastro(self):
        return self.date_joined

    @property
    def perfil_url(self):
        return reverse("accounts:profile_detail", args=[self.pk])
