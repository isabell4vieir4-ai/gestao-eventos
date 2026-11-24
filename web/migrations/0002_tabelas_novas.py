# Migração das tabelas novas da interface (vagas, equipe, checklist, orçamento, fornecedores, check-in e dono do evento).
# Escrita à mão a partir de web/models.py, para ficar guardada no projeto (não ser recriada a cada deploy).
import datetime

import django.db.models.deletion
from django.conf import settings
from django.db import migrations, models

# categorias fixas do orçamento (as mesmas de models.CATEGORIAS)
CATEGORIAS = [
    ('estrutura', 'Estrutura'),
    ('alimentacao', 'Alimentação'),
    ('divulgacao', 'Divulgação'),
    ('brindes', 'Brindes'),
    ('outros', 'Outros'),
]


class Migration(migrations.Migration):

    dependencies = [
        ('eventos', '0001_initial'),
        ('web', '0001_initial'),
        migrations.swappable_dependency(settings.AUTH_USER_MODEL),
    ]

    operations = [
        migrations.CreateModel(
            name='VagasEvento',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('vagas', models.PositiveIntegerField(default=0)),
                ('evento', models.OneToOneField(on_delete=django.db.models.deletion.CASCADE, related_name='vagas_evento', to='eventos.evento')),
            ],
        ),
        migrations.CreateModel(
            name='MembroEquipe',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('nome', models.CharField(max_length=120)),
                ('funcao', models.CharField(max_length=120)),
                ('evento', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='equipe', to='eventos.evento')),
            ],
            options={'ordering': ['nome']},
        ),
        migrations.CreateModel(
            name='Tarefa',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('titulo', models.CharField(max_length=200)),
                ('grupo', models.CharField(choices=[('local', 'Local e estrutura'), ('divulgacao', 'Divulgação'), ('pessoas', 'Pessoas'), ('financeiro', 'Financeiro'), ('outros', 'Outros')], default='outros', max_length=20)),
                ('prazo', models.DateField(blank=True, null=True)),
                ('concluida', models.BooleanField(default=False)),
                ('evento', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='tarefas', to='eventos.evento')),
                ('responsavel', models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.SET_NULL, related_name='tarefas', to='web.membroequipe')),
            ],
            options={'ordering': ['concluida', 'prazo', 'id']},
        ),
        migrations.CreateModel(
            name='PrevisaoOrcamento',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('categoria', models.CharField(choices=CATEGORIAS, max_length=20)),
                ('valor', models.DecimalField(decimal_places=2, default=0, max_digits=10)),
                ('evento', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='previsoes', to='eventos.evento')),
            ],
        ),
        migrations.AddConstraint(
            model_name='previsaoorcamento',
            constraint=models.UniqueConstraint(fields=('evento', 'categoria'), name='previsao_unica_por_categoria'),
        ),
        migrations.CreateModel(
            name='Lancamento',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('categoria', models.CharField(choices=CATEGORIAS, max_length=20)),
                ('descricao', models.CharField(max_length=200)),
                ('valor', models.DecimalField(decimal_places=2, max_digits=10)),
                ('data', models.DateField(default=datetime.date.today)),
                ('evento', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='lancamentos', to='eventos.evento')),
            ],
            options={'ordering': ['-data', '-id']},
        ),
        migrations.CreateModel(
            name='Fornecedor',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('nome', models.CharField(max_length=150)),
                ('categoria', models.CharField(choices=CATEGORIAS, max_length=20)),
                ('telefone', models.CharField(blank=True, max_length=30)),
                ('valor', models.DecimalField(decimal_places=2, max_digits=10)),
                ('vencimento', models.DateField(blank=True, null=True)),
                ('pago', models.BooleanField(default=False)),
                ('evento', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='fornecedores', to='eventos.evento')),
            ],
            options={'ordering': ['pago', 'vencimento', 'nome']},
        ),
        migrations.CreateModel(
            name='CheckIn',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('momento', models.DateTimeField(auto_now_add=True)),
                ('evento', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='checkins', to='eventos.evento')),
                ('participante', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='checkins', to='eventos.participante')),
            ],
        ),
        migrations.AddConstraint(
            model_name='checkin',
            constraint=models.UniqueConstraint(fields=('evento', 'participante'), name='checkin_unico_por_pessoa'),
        ),
        migrations.CreateModel(
            name='DonoEvento',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('evento', models.OneToOneField(on_delete=django.db.models.deletion.CASCADE, related_name='dono', to='eventos.evento')),
                ('usuario', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='eventos_criados', to=settings.AUTH_USER_MODEL)),
            ],
        ),
    ]
