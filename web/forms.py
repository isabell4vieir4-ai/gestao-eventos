from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User
from eventos.models import Evento, Atividade, Participante  # só LEMOS os models da colega, não alteramos
from .models import CATEGORIAS, MembroEquipe, Tarefa, Lancamento, Fornecedor

# campo de data reaproveitado nos formulários (abre o calendário do navegador)
def campo_data():
    return forms.DateInput(format='%Y-%m-%d', attrs={'type': 'date'})

class EventoForm(forms.ModelForm):
    # ModelForm monta o formulário sozinho a partir dos campos do Evento
    # ALTERADO: campo extra "vagas". Ele não é do model da dupla; a view grava na tabela VagasEvento
    vagas = forms.IntegerField(required=False, min_value=0, label='Vagas (0 = sem limite)',
                               widget=forms.NumberInput(attrs={'placeholder': 'Ex.: 120'}))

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
            'data_inicio': campo_data(),
            'data_fim': campo_data(),
            'local': forms.TextInput(attrs={'placeholder': 'Ex.: Auditório Principal'}),
        }

    def clean(self):
        # NOVO: o término não pode ser antes do início
        dados = super().clean()
        inicio, fim = dados.get('data_inicio'), dados.get('data_fim')
        if inicio and fim and fim < inicio:
            self.add_error('data_fim', 'O término precisa ser depois do início.')
        return dados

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

# ===== NOVO: formulários das telas novas =====

class InscricaoForm(forms.Form):
    # NOVO: inscrição feita pelo próprio participante.
    # É um Form comum (e não ModelForm) porque o e-mail já pode existir no banco: nesse caso reaproveitamos o cadastro
    codigo = forms.CharField(max_length=8, label='Código do evento',
                             widget=forms.TextInput(attrs={'class': 'campo-codigo', 'placeholder': 'K7M4QX', 'autocomplete': 'off'}))
    nome = forms.CharField(max_length=200, label='Nome completo', widget=forms.TextInput(attrs={'placeholder': 'Nome completo'}))
    email = forms.EmailField(label='E-mail', widget=forms.EmailInput(attrs={'placeholder': 'nome@email.com'}))
    celular = forms.CharField(max_length=20, label='Celular', widget=forms.TextInput(attrs={'placeholder': '(61) 99999-0000'}))
    tipo = forms.ChoiceField(choices=Participante.TIPO_CHOICES, label='Tipo')

    def clean_codigo(self):
        # tira espaços e deixa em maiúsculas, igual ao que o código guardado no banco
        return self.cleaned_data['codigo'].strip().upper()

    def clean_email(self):
        # e-mail sempre em minúsculas, para não duplicar o cadastro por causa de maiúsculas
        return self.cleaned_data['email'].strip().lower()

class TarefaForm(forms.ModelForm):
    # NOVO: tarefa do checklist
    class Meta:
        model = Tarefa
        fields = ['titulo', 'grupo', 'responsavel', 'prazo']
        labels = {'titulo': 'Tarefa', 'grupo': 'Grupo', 'responsavel': 'Responsável', 'prazo': 'Prazo'}
        widgets = {
            'titulo': forms.TextInput(attrs={'placeholder': 'Ex.: Confirmar o som', 'autofocus': True}),
            'prazo': campo_data(),
        }

    def __init__(self, *args, evento=None, **kwargs):
        super().__init__(*args, **kwargs)
        # a lista de responsáveis mostra só a equipe deste evento
        self.fields['responsavel'].queryset = MembroEquipe.objects.filter(evento=evento)
        self.fields['responsavel'].empty_label = 'Definir depois'

class LancamentoForm(forms.ModelForm):
    # NOVO: gasto real do orçamento
    class Meta:
        model = Lancamento
        fields = ['descricao', 'categoria', 'valor', 'data']
        labels = {'descricao': 'Descrição', 'categoria': 'Categoria', 'valor': 'Valor (R$)', 'data': 'Data'}
        widgets = {
            'descricao': forms.TextInput(attrs={'placeholder': 'Ex.: Aluguel do projetor', 'autofocus': True}),
            'valor': forms.NumberInput(attrs={'step': '0.01', 'min': '0'}),
            'data': campo_data(),
        }

class PrevisaoForm(forms.Form):
    # NOVO: valor previsto de cada categoria do orçamento (um campo por categoria)
    def __init__(self, *args, previsoes=None, **kwargs):
        super().__init__(*args, **kwargs)
        previsoes = previsoes or {}
        for chave, nome in CATEGORIAS:
            self.fields[chave] = forms.DecimalField(
                label=nome, min_value=0, max_digits=10, decimal_places=2,
                initial=previsoes.get(chave, 0),
                widget=forms.NumberInput(attrs={'step': '0.01', 'min': '0'}))

class MembroForm(forms.ModelForm):
    # NOVO: membro da equipe
    class Meta:
        model = MembroEquipe
        fields = ['nome', 'funcao']
        labels = {'nome': 'Nome', 'funcao': 'Função'}
        widgets = {
            'nome': forms.TextInput(attrs={'placeholder': 'Nome completo', 'autofocus': True}),
            'funcao': forms.TextInput(attrs={'placeholder': 'Ex.: Logística'}),
        }

class FornecedorForm(forms.ModelForm):
    # NOVO: fornecedor contratado
    class Meta:
        model = Fornecedor
        fields = ['nome', 'categoria', 'telefone', 'valor', 'vencimento']
        labels = {'nome': 'Fornecedor', 'categoria': 'Categoria', 'telefone': 'Telefone',
                  'valor': 'Valor (R$)', 'vencimento': 'Vencimento do pagamento'}
        widgets = {
            'nome': forms.TextInput(attrs={'placeholder': 'Ex.: Buffet Sabor e Cia', 'autofocus': True}),
            'telefone': forms.TextInput(attrs={'placeholder': '(61) 3333-0000'}),
            'valor': forms.NumberInput(attrs={'step': '0.01', 'min': '0'}),
            'vencimento': campo_data(),
        }


class CadastroForm(UserCreationForm):
    # NOVO: criar conta de organizador. O UserCreationForm do Django já valida a senha (tamanho, senha comum)
    # e confere se as duas senhas digitadas são iguais; aqui só pedimos também o e-mail
    email = forms.EmailField(label='E-mail', widget=forms.EmailInput(attrs={'placeholder': 'nome@email.com', 'autocomplete': 'email'}))

    class Meta:
        model = User
        fields = ['username', 'email']
        labels = {'username': 'Usuário'}

    def clean_email(self):
        # e-mail em minúsculas e sem repetir: duas contas não podem usar o mesmo e-mail
        email = self.cleaned_data['email'].strip().lower()
        if User.objects.filter(email__iexact=email).exists():
            raise forms.ValidationError('Já existe uma conta com este e-mail.')
        return email
