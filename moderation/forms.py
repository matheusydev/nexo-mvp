from django import forms
from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError

from opportunities.models import Opportunity

from .models import Report

User = get_user_model()


class ReportForm(forms.ModelForm):
    class Meta:
        model = Report
        fields = ("opportunity", "reason")
        error_messages = {"reason": {"required": "Descreva o motivo da denúncia."}}


# Formulários dos modais da administração. Campos inválidos (id inexistente, motivo vazio) viram 400.

class SuspendForm(forms.Form):
    user = forms.ModelChoiceField(queryset=User.objects.filter(is_staff=False))
    reason = forms.CharField(max_length=500)
    report = forms.ModelChoiceField(queryset=Report.objects.select_related("opportunity"), required=False)

    def clean(self):
        cleaned = super().clean()
        report, user = cleaned.get("report"), cleaned.get("user")
        if report and user and (report.opportunity is None or report.opportunity.author_id != user.pk):
            raise ValidationError("A denúncia não é sobre uma publicação deste usuário.")
        return cleaned


class ReactivateForm(forms.Form):
    user = forms.ModelChoiceField(queryset=User.objects.filter(is_staff=False))


class RemoveForm(forms.Form):
    opportunity = forms.ModelChoiceField(queryset=Opportunity.objects.all())
    reason = forms.CharField(max_length=500)
    report = forms.ModelChoiceField(queryset=Report.objects.all(), required=False)

    def clean(self):
        cleaned = super().clean()
        report, opportunity = cleaned.get("report"), cleaned.get("opportunity")
        if report and opportunity and report.opportunity_id != opportunity.pk:
            raise ValidationError("A denúncia não é sobre esta publicação.")
        return cleaned


class DismissForm(forms.Form):
    report = forms.ModelChoiceField(queryset=Report.objects.all())
