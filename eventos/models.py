from django.db import models

class Participante(models.Model):
    TIPO_CHOICES = [
        ('estudante', 'Estudante'),
        ('convidado', 'Convidado'),
        ('palestrante', 'Palestrante'),
        ('outro', 'Outro'),
    ]
    
    nome = models.CharField(max_length=200)
    email = models.EmailField(unique=True)
    celular = models.CharField(max_length=20)
    tipo = models.CharField(max_length=20, choices=TIPO_CHOICES)

    def __str__(self):
        return self.nome

class Evento(models.Model):
    nome = models.CharField(max_length=200)
    descricao = models.TextField()
    data_inicio = models.DateField()
    data_fim = models.DateField()
    local = models.CharField(max_length=200)
    
    # Relação N:N com Participantes
    participantes = models.ManyToManyField(Participante, related_name='eventos_inscritos', blank=True)

    def __str__(self):
        return self.nome

class Atividade(models.Model):
    TIPO_CHOICES = [
        ('workshop', 'Workshop'),
        ('palestra', 'Palestra'),
        ('oficina', 'Oficina'),
        ('outro', 'Outro'),
    ]

    titulo = models.CharField(max_length=200)
    descricao = models.TextField()
    horario_inicio = models.DateTimeField()
    horario_fim = models.DateTimeField()
    tipo = models.CharField(max_length=20, choices=TIPO_CHOICES)
    
    # Relação 1:N com Evento
    evento = models.ForeignKey(Evento, on_delete=models.CASCADE, related_name='atividades')
    
    # Relação 1:N com Participante (Responsável)
    responsavel = models.ForeignKey(Participante, on_delete=models.SET_NULL, null=True, blank=True, related_name='atividades_responsaveis')

    def __str__(self):
        return self.titulo