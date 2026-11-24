import secrets
from datetime import date
from django.conf import settings
from django.db import models
from eventos.models import Evento, Participante  # só LEMOS os models da colega, não alteramos

# ===== 1. CÓDIGO DE ACESSO (já existia) =====

# letras e números sem O, 0, I e 1, para ninguém confundir ao digitar
ALFABETO = 'ABCDEFGHJKLMNPQRSTUVWXYZ23456789'

def gerar_codigo():
    # sorteia 6 caracteres do alfabeto (secrets é o sorteio seguro do Python)
    return ''.join(secrets.choice(ALFABETO) for _ in range(6))

class CodigoAcesso(models.Model):
    # 1 para 1: cada evento tem um único código
    evento = models.OneToOneField(Evento, on_delete=models.CASCADE, related_name='codigo_acesso')
    # unique=True: dois eventos nunca têm o mesmo código; blank=True: pode vir vazio, a gente gera
    codigo = models.CharField(max_length=8, unique=True, blank=True)

    def save(self, *args, **kwargs):
        # se ainda não tem código, gera um que não exista no banco
        if not self.codigo:
            novo = gerar_codigo()
            while CodigoAcesso.objects.filter(codigo=novo).exists():
                novo = gerar_codigo()
            self.codigo = novo
        super().save(*args, **kwargs)  # salva de verdade

    def __str__(self):
        # texto que aparece no admin
        return f'{self.evento} - {self.codigo}'

# ===== 2. TABELAS NOVAS (NOVO): ficam no app web para não mexer nos models da dupla =====

# categorias do orçamento: fixas, usadas no orçamento, nos lançamentos e nos fornecedores
CATEGORIAS = [
    ('estrutura', 'Estrutura'),
    ('alimentacao', 'Alimentação'),
    ('divulgacao', 'Divulgação'),
    ('brindes', 'Brindes'),
    ('outros', 'Outros'),
]

class VagasEvento(models.Model):
    # NOVO: guarda o limite de vagas do evento (o model da dupla não tem esse campo)
    evento = models.OneToOneField(Evento, on_delete=models.CASCADE, related_name='vagas_evento')
    # 0 significa "sem limite de vagas"
    vagas = models.PositiveIntegerField(default=0)

    def __str__(self):
        return f'{self.evento} - {self.vagas} vagas'

class MembroEquipe(models.Model):
    # NOVO: pessoa da equipe organizadora do evento (não é participante)
    evento = models.ForeignKey(Evento, on_delete=models.CASCADE, related_name='equipe')
    nome = models.CharField(max_length=120)
    funcao = models.CharField(max_length=120)  # ex.: Logística, Comunicação

    class Meta:
        ordering = ['nome']

    def __str__(self):
        return f'{self.nome} ({self.funcao})'

class Tarefa(models.Model):
    # NOVO: item do checklist do evento
    GRUPOS = [
        ('local', 'Local e estrutura'),
        ('divulgacao', 'Divulgação'),
        ('pessoas', 'Pessoas'),
        ('financeiro', 'Financeiro'),
        ('outros', 'Outros'),
    ]
    evento = models.ForeignKey(Evento, on_delete=models.CASCADE, related_name='tarefas')
    titulo = models.CharField(max_length=200)
    grupo = models.CharField(max_length=20, choices=GRUPOS, default='outros')
    # se o membro for apagado, a tarefa continua, só fica sem responsável
    responsavel = models.ForeignKey(MembroEquipe, on_delete=models.SET_NULL, null=True, blank=True, related_name='tarefas')
    prazo = models.DateField(null=True, blank=True)
    concluida = models.BooleanField(default=False)

    class Meta:
        # pendentes primeiro, e dentro delas as de prazo mais próximo
        ordering = ['concluida', 'prazo', 'id']

    def __str__(self):
        return self.titulo

class PrevisaoOrcamento(models.Model):
    # NOVO: quanto o organizador previu gastar em cada categoria
    evento = models.ForeignKey(Evento, on_delete=models.CASCADE, related_name='previsoes')
    categoria = models.CharField(max_length=20, choices=CATEGORIAS)
    valor = models.DecimalField(max_digits=10, decimal_places=2, default=0)

    class Meta:
        # só pode existir uma previsão por categoria em cada evento
        constraints = [models.UniqueConstraint(fields=['evento', 'categoria'], name='previsao_unica_por_categoria')]

    def __str__(self):
        return f'{self.evento} - {self.categoria}'

class Lancamento(models.Model):
    # NOVO: um gasto real do evento (a soma dos lançamentos é o "gasto" do orçamento)
    evento = models.ForeignKey(Evento, on_delete=models.CASCADE, related_name='lancamentos')
    categoria = models.CharField(max_length=20, choices=CATEGORIAS)
    descricao = models.CharField(max_length=200)
    valor = models.DecimalField(max_digits=10, decimal_places=2)
    data = models.DateField(default=date.today)  # date.today sem parênteses: roda na hora de salvar

    class Meta:
        ordering = ['-data', '-id']

    def __str__(self):
        return f'{self.descricao} - {self.valor}'

class Fornecedor(models.Model):
    # NOVO: empresa contratada para o evento
    evento = models.ForeignKey(Evento, on_delete=models.CASCADE, related_name='fornecedores')
    nome = models.CharField(max_length=150)
    categoria = models.CharField(max_length=20, choices=CATEGORIAS)
    telefone = models.CharField(max_length=30, blank=True)
    valor = models.DecimalField(max_digits=10, decimal_places=2)
    vencimento = models.DateField(null=True, blank=True)  # quando o pagamento vence
    pago = models.BooleanField(default=False)

    class Meta:
        ordering = ['pago', 'vencimento', 'nome']

    def __str__(self):
        return self.nome

class CheckIn(models.Model):
    # NOVO: registro de presença de um participante no evento
    evento = models.ForeignKey(Evento, on_delete=models.CASCADE, related_name='checkins')
    participante = models.ForeignKey(Participante, on_delete=models.CASCADE, related_name='checkins')
    momento = models.DateTimeField(auto_now_add=True)  # preenchido sozinho na hora do check-in

    class Meta:
        # a mesma pessoa não faz check-in duas vezes no mesmo evento
        constraints = [models.UniqueConstraint(fields=['evento', 'participante'], name='checkin_unico_por_pessoa')]

    def __str__(self):
        return f'{self.participante} em {self.evento}'


class DonoEvento(models.Model):
    # NOVO: guarda QUEM criou o evento, para cada organizador ver só os seus (o model da dupla não tem dono)
    evento = models.OneToOneField(Evento, on_delete=models.CASCADE, related_name='dono')
    usuario = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='eventos_criados')

    def __str__(self):
        return f'{self.evento} - {self.usuario}'
