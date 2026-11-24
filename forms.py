from django import forms
from .models import Evento

class EventoForm(forms.ModelForm):
    class Meta:
        model = Evento
        fields = ["nome", "descricao", "data_inicio", "data_fim", "local"]
        widgets = {
            "nome": forms.TextInput(attrs={"placeholder": "Ex.: Semana Acadêmica de TI", "autofocus": True}),
            "descricao": forms.Textarea(attrs={"placeholder": "Descreva os objetivos e temas do evento...", "rows": 3}),
            # O type="date" faz o navegador mostrar aquele calendário bonitinho para escolher a data
            "data_inicio": forms.DateInput(attrs={"type": "date"}),
            "data_fim": forms.DateInput(attrs={"type": "date"}),
            "local": forms.TextInput(attrs={"placeholder": "Ex.: Auditório Principal"}),
        }