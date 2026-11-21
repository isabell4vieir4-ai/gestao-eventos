from django import forms
from eventos.models import Evento  # só LEMOS o model da colega, não alteramos

class EventoForm(forms.ModelForm):
    # ModelForm monta o formulário sozinho a partir dos campos do Evento
    class Meta:
        model = Evento
        fields = ['nome', 'descricao', 'data_inicio', 'data_fim', 'local']
        labels = {  # os nomes que aparecem em cima de cada campo
            'nome': 'Nome do evento',
            'descricao': 'Descrição',
            'data_inicio': 'Data de início',
            'data_fim': 'Data de término',
            'local': 'Local',
        }
        widgets = {  # o tipo de caixa de cada campo
            'nome': forms.TextInput(attrs={'placeholder': 'Ex.: Semana Acadêmica de TI', 'autofocus': True}),
            'descricao': forms.Textarea(attrs={'placeholder': 'Objetivos e temas do evento', 'rows': 4}),
            'data_inicio': forms.DateInput(format='%Y-%m-%d', attrs={'type': 'date'}),  # abre o calendário
            'data_fim': forms.DateInput(format='%Y-%m-%d', attrs={'type': 'date'}),
            'local': forms.TextInput(attrs={'placeholder': 'Ex.: Auditório Principal'}),
        }