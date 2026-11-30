from django import forms
from django.contrib.auth import get_user_model
from django.contrib.auth.forms import AuthenticationForm, BaseUserCreationForm
from django.core.exceptions import ValidationError

from config.forms import SkillsField
from opportunities.models import Category

User = get_user_model()

MAX_PHOTO_SIZE = 2 * 1024 * 1024
PHOTO_FORMATS = {"JPEG", "PNG", "WEBP"}


class LoginForm(AuthenticationForm):
    username = forms.EmailField(label="E-mail", widget=forms.EmailInput(attrs={"autofocus": True}))

    error_messages = {
        **AuthenticationForm.error_messages,
        "invalid_login": "E-mail ou senha incorretos.",
        "suspended": "Sua conta está suspensa. Entre em contato com a administração.",
    }

    def clean(self):
        email = self.cleaned_data.get("username")
        password = self.cleaned_data.get("password")
        if email and password:
            # O backend recusa suspensos como credencial inválida; aqui a mensagem
            # específica só aparece para quem acertou a senha.
            user = User.objects.filter(email__iexact=email).first()
            if user is not None and user.is_suspended and user.check_password(password):
                raise ValidationError(self.error_messages["suspended"], code="suspended")
        return super().clean()


class CadastroForm(BaseUserCreationForm):
    class Meta:
        model = User
        fields = ("full_name", "email")

    def clean_email(self):
        email = User.objects.normalize_email(self.cleaned_data["email"])
        if User.objects.filter(email__iexact=email).exists():
            raise ValidationError("Já existe uma conta com este e-mail.", code="unique")
        return email


class ProfileForm(forms.ModelForm):
    headline = forms.CharField(max_length=80, error_messages={"required": "Informe sua área."})
    interests = forms.MultipleChoiceField(choices=Category.choices, required=False)
    skills = SkillsField(max_skills=User.MAX_SKILLS)
    portfolio_url = forms.URLField(required=False, assume_scheme="https")
    linkedin_url = forms.URLField(required=False, assume_scheme="https")
    github_url = forms.URLField(required=False, assume_scheme="https")

    class Meta:
        model = User
        fields = ("photo", "full_name", "headline", "location", "bio", "interests", "availability", "work_format",
                  "skills", "experience", "education", "certifications", "portfolio_url", "linkedin_url",
                  "github_url", "show_email")
        error_messages = {"full_name": {"required": "Informe seu nome."}}

    def clean_photo(self):
        photo = self.cleaned_data.get("photo")
        # forms.ImageField já confirmou que é imagem (Pillow) e anexou .image só em envio novo.
        imagem = getattr(photo, "image", None)
        if imagem is not None:
            if imagem.format not in PHOTO_FORMATS:
                raise ValidationError("Envie uma imagem JPG, PNG ou WebP.")
            if photo.size > MAX_PHOTO_SIZE:
                raise ValidationError("A foto pode ter até 2 MB.")
        return photo

    def save(self, commit=True):
        antiga = self.initial.get("photo")
        user = super().save(commit)
        if commit and "photo" in self.changed_data and antiga:
            antiga.storage.delete(antiga.name)
        return user
