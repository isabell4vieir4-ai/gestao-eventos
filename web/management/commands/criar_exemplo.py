# criar_exemplo.py — comando que cria um evento de exemplo COMPLETO (programação, participantes, equipe,
# checklist, orçamento, fornecedores e check-in), para mostrar o sistema funcionando.
# Uso: python manage.py criar_exemplo   (cria para cada organizador que ainda não tem nenhum evento)
from datetime import date, datetime, time, timedelta
from decimal import Decimal

from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand
from django.utils import timezone

from eventos.models import Evento, Participante, Atividade
from web.models import (CodigoAcesso, DonoEvento, VagasEvento, MembroEquipe, Tarefa,
                        PrevisaoOrcamento, Lancamento, Fornecedor, CheckIn)

NOME = 'Semana de Inovação e Gestão'


def _hora(dia, h, m=0):
    # monta um horário com fuso (o Django exige fuso nos campos de data e hora)
    return timezone.make_aware(datetime.combine(dia, time(h, m)))


class Command(BaseCommand):
    help = 'Cria um evento de exemplo completo para cada organizador que ainda não tem eventos.'

    def handle(self, *args, **opcoes):
        Usuario = get_user_model()
        for usuario in Usuario.objects.all():
            # só cria para quem ainda não tem nenhum evento (assim não duplica a cada deploy)
            if DonoEvento.objects.filter(usuario=usuario).exists():
                continue
            self._criar(usuario)
            self.stdout.write(f'Evento de exemplo criado para {usuario}.')

    def _criar(self, usuario):
        hoje = date.today()
        d1, d2, d3 = hoje + timedelta(days=7), hoje + timedelta(days=8), hoje + timedelta(days=9)

        # --- evento, dono, código e vagas ---
        evento = Evento.objects.create(
            nome=NOME,
            descricao='Três dias de palestras, workshops e oficinas sobre inovação, gestão de projetos e carreira.',
            data_inicio=d1, data_fim=d3, local='Auditório Central - Campus Darcy Ribeiro, Brasília')
        DonoEvento.objects.create(evento=evento, usuario=usuario)
        CodigoAcesso.objects.create(evento=evento)
        VagasEvento.objects.create(evento=evento, vagas=40)

        # --- participantes (e-mail é único no sistema, por isso get_or_create) ---
        gente = [
            ('Ana Souza', 'ana.exemplo@exemplo.com', 'estudante'),
            ('Bruno Lima', 'bruno.exemplo@exemplo.com', 'estudante'),
            ('Carla Mendes', 'carla.exemplo@exemplo.com', 'convidado'),
            ('Daniel Rocha', 'daniel.exemplo@exemplo.com', 'estudante'),
            ('Elisa Prado', 'elisa.exemplo@exemplo.com', 'convidado'),
            ('Felipe Alves', 'felipe.exemplo@exemplo.com', 'estudante'),
            ('Gabriela Nunes', 'gabriela.exemplo@exemplo.com', 'estudante'),
            ('Henrique Dias', 'henrique.exemplo@exemplo.com', 'outro'),
            ('Dra. Helena Castro', 'helena.exemplo@exemplo.com', 'palestrante'),
            ('Prof. Marcos Vieira', 'marcos.exemplo@exemplo.com', 'palestrante'),
            ('Renata Falcão', 'renata.exemplo@exemplo.com', 'palestrante'),
        ]
        pessoas = []
        for i, (nome, email, tipo) in enumerate(gente):
            p, _ = Participante.objects.get_or_create(
                email=email, defaults={'nome': nome, 'tipo': tipo, 'celular': f'(61) 99999-00{i:02d}'})
            pessoas.append(p)
        evento.participantes.add(*pessoas)
        helena, marcos, renata = pessoas[8], pessoas[9], pessoas[10]

        # --- programação: 3 dias; a oficina das 10h30 do dia 1 bate com a palestra (mesma responsável) ---
        Atividade.objects.create(evento=evento, titulo='Abertura e boas-vindas', tipo='palestra', responsavel=marcos,
            descricao='Apresentação da programação e dos objetivos da semana.',
            horario_inicio=_hora(d1, 9), horario_fim=_hora(d1, 10))
        Atividade.objects.create(evento=evento, titulo='Inovação nas organizações públicas', tipo='palestra', responsavel=helena,
            descricao='Casos reais de inovação na gestão pública.',
            horario_inicio=_hora(d1, 10), horario_fim=_hora(d1, 11, 30))
        Atividade.objects.create(evento=evento, titulo='Oficina de design de serviços', tipo='oficina', responsavel=helena,
            descricao='Mapeamento da jornada do usuário em grupo.',
            horario_inicio=_hora(d1, 11), horario_fim=_hora(d1, 12, 30))  # conflito proposital
        Atividade.objects.create(evento=evento, titulo='Workshop de gestão de projetos', tipo='workshop', responsavel=renata,
            descricao='Cronograma, riscos e entregas com exemplos práticos.',
            horario_inicio=_hora(d1, 14), horario_fim=_hora(d1, 17))
        Atividade.objects.create(evento=evento, titulo='Dados para decisão', tipo='palestra', responsavel=marcos,
            descricao='Como transformar dados em decisões melhores.',
            horario_inicio=_hora(d2, 9), horario_fim=_hora(d2, 10, 30))
        Atividade.objects.create(evento=evento, titulo='Oficina de apresentações', tipo='oficina', responsavel=renata,
            descricao='Estrutura e fala em apresentações profissionais.',
            horario_inicio=_hora(d2, 14), horario_fim=_hora(d2, 16))
        Atividade.objects.create(evento=evento, titulo='Carreira em administração', tipo='palestra', responsavel=helena,
            descricao='Caminhos de carreira e dicas para entrar no mercado.',
            horario_inicio=_hora(d3, 9), horario_fim=_hora(d3, 10, 30))
        Atividade.objects.create(evento=evento, titulo='Encerramento e entrega de certificados', tipo='outro', responsavel=marcos,
            descricao='Fechamento do evento e foto da turma.',
            horario_inicio=_hora(d3, 11), horario_fim=_hora(d3, 12))

        # --- equipe e checklist ---
        lara = MembroEquipe.objects.create(evento=evento, nome='Lara Ferreira', funcao='Coordenação')
        tiago = MembroEquipe.objects.create(evento=evento, nome='Tiago Barros', funcao='Logística')
        mia = MembroEquipe.objects.create(evento=evento, nome='Mia Teixeira', funcao='Comunicação')
        caio = MembroEquipe.objects.create(evento=evento, nome='Caio Ramos', funcao='Financeiro')
        tarefas = [
            ('Reservar o auditório', 'local', tiago, hoje - timedelta(days=10), True),
            ('Contratar som e projetor', 'local', tiago, hoje + timedelta(days=2), False),
            ('Montar o coffee break', 'local', tiago, hoje + timedelta(days=5), False),
            ('Criar a arte de divulgação', 'divulgacao', mia, hoje - timedelta(days=6), True),
            ('Divulgar nas redes sociais', 'divulgacao', mia, hoje - timedelta(days=1), False),  # atrasada
            ('Confirmar os palestrantes', 'pessoas', lara, hoje - timedelta(days=4), True),
            ('Enviar o ingresso aos inscritos', 'pessoas', lara, hoje + timedelta(days=4), False),
            ('Fechar o orçamento com a coordenação', 'financeiro', caio, hoje + timedelta(days=1), False),
        ]
        for titulo, grupo, resp, prazo, feita in tarefas:
            Tarefa.objects.create(evento=evento, titulo=titulo, grupo=grupo, responsavel=resp, prazo=prazo, concluida=feita)

        # --- orçamento: previsto por categoria e gastos reais ---
        for cat, valor in [('estrutura', 3000), ('alimentacao', 2500), ('divulgacao', 800), ('brindes', 600), ('outros', 400)]:
            PrevisaoOrcamento.objects.create(evento=evento, categoria=cat, valor=Decimal(valor))
        for cat, desc, valor, dias in [
            ('estrutura', 'Sinal do aluguel do auditório', 1200, -9),
            ('divulgacao', 'Impressão de cartazes', 320, -5),
            ('brindes', 'Canetas e blocos personalizados', 540, -3),
            ('alimentacao', 'Sinal do coffee break', 900, -2),
        ]:
            Lancamento.objects.create(evento=evento, categoria=cat, descricao=desc, valor=Decimal(valor), data=hoje + timedelta(days=dias))

        # --- fornecedores (um já pago, um vencendo, um atrasado) ---
        Fornecedor.objects.create(evento=evento, nome='Auditório Central', categoria='estrutura', telefone='(61) 3333-1000',
            valor=Decimal('2400'), vencimento=hoje - timedelta(days=9), pago=True)
        Fornecedor.objects.create(evento=evento, nome='Som & Luz Brasília', categoria='estrutura', telefone='(61) 3333-2000',
            valor=Decimal('1100'), vencimento=hoje + timedelta(days=3), pago=False)
        Fornecedor.objects.create(evento=evento, nome='Café Cerrado Buffet', categoria='alimentacao', telefone='(61) 3333-3000',
            valor=Decimal('2200'), vencimento=hoje + timedelta(days=6), pago=False)
        Fornecedor.objects.create(evento=evento, nome='Gráfica Rápida', categoria='divulgacao', telefone='(61) 3333-4000',
            valor=Decimal('320'), vencimento=hoje - timedelta(days=1), pago=False)  # atrasado

        # --- check-in de alguns participantes (para a tela de presença mostrar números) ---
        for p in pessoas[:5]:
            CheckIn.objects.create(evento=evento, participante=p)
