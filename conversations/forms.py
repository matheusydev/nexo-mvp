from django import forms

from .models import Message


class MessageForm(forms.ModelForm):
    class Meta:
        model = Message
        fields = ("body",)
        error_messages = {"body": {"required": "Escreva uma mensagem."}}
