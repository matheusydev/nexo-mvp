from django import forms
from django.core.exceptions import ValidationError

MAX_SKILL_LENGTH = 30


class SkillsField(forms.CharField):
    """Habilidades: chegam como texto separado por vírgula (campo oculto id_skills) e viram lista.

    Os templates leem form.skills.value direto no input, então a lista volta como texto em prepare_value.
    """

    def __init__(self, *, max_skills, **kwargs):
        kwargs.setdefault("required", False)
        super().__init__(**kwargs)
        self.max_skills = max_skills

    def prepare_value(self, value):
        return ", ".join(value) if isinstance(value, list) else value

    def to_python(self, value):
        skills = []
        for skill in super().to_python(value).split(","):
            skill = " ".join(skill.split())
            if skill and skill.casefold() not in (s.casefold() for s in skills):
                skills.append(skill)
        return skills

    def validate(self, value):
        super().validate(value)
        if len(value) > self.max_skills:
            raise ValidationError(f"Informe no máximo {self.max_skills} habilidades.")
        if any(len(skill) > MAX_SKILL_LENGTH for skill in value):
            raise ValidationError(f"Cada habilidade pode ter até {MAX_SKILL_LENGTH} caracteres.")
