import segno
from decimal import Decimal
from datetime import date, datetime, timedelta, timezone
from django.db.models import Sum
from .models import CATEGORIAS, PrevisaoOrcamento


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


# ===== NOVO: números da Visão geral e do Orçamento =====

def _pct(parte, total):
    # porcentagem de 0 a 100 (nunca passa de 100, para a barra não vazar da caixa)
    if not total:
        return 0
    return min(round(parte * 100 / total), 100)

def achar_conflitos(atividades):
    # conflito: a MESMA pessoa em duas atividades que se sobrepõem no horário
    por_responsavel = {}
    for a in atividades:
        if a.responsavel_id:
            por_responsavel.setdefault(a.responsavel_id, []).append(a)
    conflitos = []
    for lista in por_responsavel.values():
        for i, x in enumerate(lista):
            for y in lista[i + 1:]:
                # se sobrepõem quando cada uma começa ANTES de a outra terminar
                if x.horario_inicio < y.horario_fim and y.horario_inicio < x.horario_fim:
                    conflitos.append((x, y))
    return conflitos

def total_vagas(evento):
    # limite de vagas do evento; 0 significa "sem limite" (ou nunca foi definido)
    registro = getattr(evento, 'vagas_evento', None)
    return registro.vagas if registro else 0

def esta_lotado(evento):
    vagas = total_vagas(evento)
    return vagas > 0 and evento.participantes.count() >= vagas

def resumo_orcamento(evento):
    # junta, por categoria, o valor previsto e o valor gasto (soma dos lançamentos)
    previsto = {p.categoria: p.valor for p in PrevisaoOrcamento.objects.filter(evento=evento)}
    gasto = {l['categoria']: l['total'] for l in evento.lancamentos.values('categoria').annotate(total=Sum('valor'))}
    categorias = []
    for chave, nome in CATEGORIAS:
        prev = previsto.get(chave, Decimal('0'))
        gas = gasto.get(chave, Decimal('0'))
        categorias.append({
            'chave': chave, 'nome': nome, 'previsto': prev, 'gasto': gas,
            'pct': _pct(gas, prev) if prev else (100 if gas else 0),
            'estourou': gas > prev,  # gastou mais do que o previsto
        })
    total_previsto = sum(c['previsto'] for c in categorias)
    total_gasto = sum(c['gasto'] for c in categorias)
    return {
        'categorias': categorias,
        'previsto': total_previsto,
        'gasto': total_gasto,
        'saldo': total_previsto - total_gasto,
        'pct_orcamento': _pct(total_gasto, total_previsto),
    }

def calcular_painel(evento):
    # junta todos os números inteligentes da Visão geral
    hoje = date.today()
    atividades = list(evento.atividades.select_related('responsavel').order_by('horario_inicio'))
    conflitos = achar_conflitos(atividades)
    sem_responsavel = [a for a in atividades if a.responsavel_id is None]

    inscritos = evento.participantes.count()
    vagas = total_vagas(evento)
    presentes = evento.checkins.count()

    tarefas = list(evento.tarefas.select_related('responsavel'))
    tarefas_ok = sum(1 for t in tarefas if t.concluida)
    pendentes = [t for t in tarefas if not t.concluida]
    atrasadas = [t for t in pendentes if t.prazo and t.prazo < hoje]
    vencendo = [t for t in pendentes if t.prazo and hoje <= t.prazo <= hoje + timedelta(days=7)]

    orc = resumo_orcamento(evento)

    # prontidão: 4 critérios, cada um vale 25%
    programacao_ok = len(atividades) > 0 and not sem_responsavel and not conflitos
    checklist_ok = len(tarefas) > 0 and tarefas_ok == len(tarefas)
    orcamento_ok = orc['previsto'] > 0 and orc['gasto'] <= orc['previsto']
    itens = [
        {'texto': 'Programação completa, com responsáveis e sem conflitos', 'ok': programacao_ok},
        {'texto': 'Checklist concluído', 'ok': checklist_ok},
        {'texto': 'Orçamento dentro do previsto', 'ok': orcamento_ok},
        {'texto': 'Participantes inscritos', 'ok': inscritos > 0},
    ]
    prontidao = sum(25 for item in itens if item['ok'])

    # "Precisa de atenção": cada aviso é (nivel, texto); nivel 'alerta' = vermelho, 'aviso' = amarelo
    atencao = []
    for x, y in conflitos:
        atencao.append(('alerta', f'Conflito de horário: {x.responsavel.nome} está em "{x.titulo}" e em "{y.titulo}".'))
    if sem_responsavel:
        atencao.append(('aviso', f'{len(sem_responsavel)} atividade(s) sem responsável.'))
    if atrasadas:
        atencao.append(('alerta', f'{len(atrasadas)} tarefa(s) atrasada(s) no checklist.'))
    if vencendo:
        atencao.append(('aviso', f'{len(vencendo)} tarefa(s) vencem nos próximos 7 dias.'))
    for c in orc['categorias']:
        if c['previsto'] > 0 and c['estourou']:
            atencao.append(('alerta', f'Orçamento de {c["nome"]} acima do previsto.'))
    a_pagar = [f for f in evento.fornecedores.all() if not f.pago and f.vencimento]
    atrasados = [f for f in a_pagar if f.vencimento < hoje]
    proximos = [f for f in a_pagar if hoje <= f.vencimento <= hoje + timedelta(days=7)]
    if atrasados:
        atencao.append(('alerta', f'{len(atrasados)} pagamento(s) de fornecedor em atraso.'))
    if proximos:
        atencao.append(('aviso', f'{len(proximos)} pagamento(s) de fornecedor vencem em 7 dias.'))
    if vagas and inscritos >= vagas:
        atencao.append(('aviso', 'O evento está lotado: não há mais vagas.'))

    contexto = {
        'prontidao': prontidao,
        'itens': itens,
        'atencao': atencao,
        'inscritos': inscritos,
        'vagas': vagas,
        'pct_inscritos': _pct(inscritos, vagas),
        'presentes': presentes,
        'pct_checkin': _pct(presentes, inscritos),
        'tarefas_total': len(tarefas),
        'tarefas_ok': tarefas_ok,
        'pct_tarefas': _pct(tarefas_ok, len(tarefas)),
        'proximas_tarefas': pendentes[:5],  # o model já ordena por prazo
    }
    contexto.update(orc)  # soma previsto, gasto, saldo e pct_orcamento
    return contexto
