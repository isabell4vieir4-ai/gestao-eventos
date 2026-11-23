from django import forms
from eventos.models import Evento, Atividade, Participante  # só LEMOS os models da colega, não alteramos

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

class AtividadeForm(forms.ModelForm):
    # formulário de atividade da programação
    class Meta:
        model = Atividade
        fields = ['titulo', 'descricao', 'tipo', 'horario_inicio', 'horario_fim', 'responsavel']
        labels = {
            'titulo': 'Título',
            'descricao': 'Descrição',
            'tipo': 'Tipo',
            'horario_inicio': 'Início',
            'horario_fim': 'Fim',
            'responsavel': 'Responsável',
        }
        widgets = {
            'titulo': forms.TextInput(attrs={'placeholder': 'Ex.: Workshop de Django', 'autofocus': True}),
            'descricao': forms.Textarea(attrs={'placeholder': 'O que vai acontecer', 'rows': 3}),
            'horario_inicio': forms.DateTimeInput(format='%Y-%m-%dT%H:%M', attrs={'type': 'datetime-local'}),
            'horario_fim': forms.DateTimeInput(format='%Y-%m-%dT%H:%M', attrs={'type': 'datetime-local'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # texto da primeira opção da lista de responsáveis
        self.fields['responsavel'].empty_label = 'Definir depois'

    def clean(self):
        # validação extra: o fim não pode ser antes do início
        dados = super().clean()
        inicio = dados.get('horario_inicio')
        fim = dados.get('horario_fim')
        if inicio and fim and fim <= inicio:
            self.add_error('horario_fim', 'O fim precisa ser depois do início.')
        return dados

class ParticipanteForm(forms.ModelForm):
    # formulário de participante (campos do model da colega)
    class Meta:
        model = Participante
        fields = ['nome', 'email', 'celular', 'tipo']
        labels = {'nome': 'Nome', 'email': 'E-mail', 'celular': 'Celular', 'tipo': 'Tipo'}
        widgets = {
            'nome': forms.TextInput(attrs={'placeholder': 'Nome completo', 'autofocus': True}),
            'email': forms.EmailInput(attrs={'placeholder': 'nome@email.com'}),
            'celular': forms.TextInput(attrs={'placeholder': '(61) 99999-0000'}),
        }