from django import forms
from .models import Ticket, TicketMessage


class TicketForm(forms.ModelForm):
    class Meta:
        model = Ticket
        fields = ["title", "description", "category", "priority"]


class MessageForm(forms.ModelForm):
    class Meta:
        model = TicketMessage
        fields = ["body"]
        labels = {"body": "Votre message"}
        