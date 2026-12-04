from django import forms

from config.forms import SkillsField

from .models import Opportunity


class OpportunityForm(forms.ModelForm):
    link = forms.URLField(required=False, assume_scheme="https")
    skills = SkillsField(max_skills=Opportunity.MAX_SKILLS)

    class Meta:
        model = Opportunity
        fields = ("modality", "title", "category", "format", "duration", "deadline", "slots", "link",
                  "description", "skills")

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # O template lê form.deadline.value direto no <input type="date">: precisa do formato ISO.
        if self.instance.deadline:
            self.initial["deadline"] = self.instance.deadline.isoformat()

    def clean(self):
        cleaned = super().clean()
        modality = cleaned.get("modality")
        # Campos da outra modalidade chegam ausentes (o JS os desabilita) e são ignorados aqui.
        if modality == Opportunity.Modality.DIVULGACAO:
            if not cleaned.get("link") and "link" not in self.errors:
                self.add_error("link", "Informe o link da oportunidade.")
            if not cleaned.get("deadline") and "deadline" not in self.errors:
                self.add_error("deadline", "Informe o prazo de inscrição.")
            self.errors.pop("slots", None)
            cleaned["slots"] = None
        elif modality == Opportunity.Modality.RECRUTAMENTO:
            if not cleaned.get("slots") and "slots" not in self.errors:
                self.add_error("slots", "Informe a quantidade de vagas.")
            self.errors.pop("link", None)
            cleaned["link"] = ""

        if self.instance.pk:
            self._validar_edicao(cleaned)
        return cleaned

    def _validar_edicao(self, cleaned):
        """Edição não pode desfazer o que já aconteceu com as candidaturas."""
        if cleaned.get("modality") and cleaned["modality"] != self.instance.modality \
                and self.instance.applications.exists():
            self.add_error("modality", "Não é possível mudar o tipo de uma publicação que já recebeu candidaturas.")
        aceitas = self.instance.accepted_count
        if cleaned.get("slots") and cleaned["slots"] < aceitas:
            self.add_error("slots", f"Já há {aceitas} candidato(s) aceito(s); as vagas não podem ficar abaixo disso.")
