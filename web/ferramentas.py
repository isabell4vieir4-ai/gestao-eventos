import segno
from collections import Counter
from eventos.models import Participante, Atividade  # ler o model
from datetime import datetime, timedelta, timezone

def gerar_qr(texto):
    # cria o QR Code como imagem embutida na página (SVG), sem JavaScript
    qr = segno.make(texto, error='m')
    return qr.svg_data_uri(scale=5, border=1, dark='#101B33', light='#F4EEDF')

def _texto(valor):
    # no .ics, vírgula, ponto e vírgula e quebra de linha precisam de "escape" (uma barra antes)
    return str(valor).replace('\\', '\\\\').replace(';', '\\;').replace(',', '\\,').replace('\n', '\\n').replace('\r', '')

def _utc(momento):
    # converte o horário para UTC, que é o que o formato .ics espera
    return momento.astimezone(timezone.utc).strftime('%Y%m%dT%H%M%SZ')

def gerar_ics(evento, atividades):
    # monta o texto do arquivo de agenda: o evento inteiro + uma entrada por atividade
    agora = datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%SZ')
    fim = evento.data_fim + timedelta(days=1)  # no .ics, o fim de um evento de dia inteiro é o dia seguinte
    linhas = ['BEGIN:VCALENDAR', 'VERSION:2.0', 'PRODID:-//Gestao de Eventos//PT-BR', 'CALSCALE:GREGORIAN']
    linhas += [
        'BEGIN:VEVENT',
        f'UID:evento{evento.id}@gestaoeventos',
        f'DTSTAMP:{agora}',
        f'DTSTART;VALUE=DATE:{evento.data_inicio:%Y%m%d}',
        f'DTEND;VALUE=DATE:{fim:%Y%m%d}',
        f'SUMMARY:{_texto(evento.nome)}',
        f'LOCATION:{_texto(evento.local)}',
        'END:VEVENT',
    ]
    for a in atividades:
        linhas += [
            'BEGIN:VEVENT',
            f'UID:atividade{a.id}@gestaoeventos',
            f'DTSTAMP:{agora}',
            f'DTSTART:{_utc(a.horario_inicio)}',
            f'DTEND:{_utc(a.horario_fim)}',
            f'SUMMARY:{_texto(a.titulo)}',
            f'LOCATION:{_texto(evento.local)}',
            f'DESCRIPTION:{_texto(a.descricao)}',
            'END:VEVENT',
        ]
    linhas.append('END:VCALENDAR')
    return '\r\n'.join(linhas) + '\r\n'


def _grafico(opcoes, contagem):
    # prepara as barras: a maior barra vale 100% e as outras ficam proporcionais
    maior = max(contagem.values(), default=0)
    barras = []
    for chave, nome in opcoes:
        total = contagem.get(chave, 0)
        largura = round(total * 100 / maior) if maior else 0
        barras.append({'nome': nome, 'total': total, 'largura': largura})
    return barras

def calcular_painel(evento):
    # junta todos os números inteligentes da Visão geral
    atividades = list(evento.atividades.select_related('responsavel').order_by('horario_inicio'))
    total_participantes = evento.participantes.count()
    sem_responsavel = [a for a in atividades if a.responsavel_id is None]

    # conflito: a mesma pessoa em duas atividades que se sobrepõem no horário
    por_responsavel = {}
    for a in atividades:
        if a.responsavel_id:
            por_responsavel.setdefault(a.responsavel_id, []).append(a)
    conflitos = []
    for lista in por_responsavel.values():
        for i, x in enumerate(lista):
            for y in lista[i + 1:]:
                if x.horario_inicio < y.horario_fim and y.horario_inicio < x.horario_fim:
                    conflitos.append((x, y))

    # prontidão: 4 critérios, cada um vale 25%
    tem_atividades = len(atividades) > 0
    itens = [
        {'texto': 'Programação com atividades', 'ok': tem_atividades},
        {'texto': 'Todas as atividades têm responsável', 'ok': tem_atividades and not sem_responsavel},
        {'texto': 'Nenhum conflito de horário', 'ok': tem_atividades and not conflitos},
        {'texto': 'Participantes inscritos', 'ok': total_participantes > 0},
    ]
    prontidao = sum(25 for item in itens if item['ok'])

    return {
        'prontidao': prontidao,
        'itens': itens,
        'conflitos': conflitos,
        'sem_responsavel': len(sem_responsavel),
        'grafico_participantes': _grafico(Participante.TIPO_CHOICES, Counter(p.tipo for p in evento.participantes.all())),
        'grafico_atividades': _grafico(Atividade.TIPO_CHOICES, Counter(a.tipo for a in atividades)),
    }