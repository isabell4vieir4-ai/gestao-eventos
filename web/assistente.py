import re
import unicodedata
from django.utils import timezone

def _palavras(texto):
    # deixa tudo minúsculo, tira os acentos e separa em palavras ("Horário?" vira "horario")
    sem_acento = ''.join(c for c in unicodedata.normalize('NFD', texto) if unicodedata.category(c) != 'Mn')
    return re.findall(r'\w+', sem_acento.lower())

def _tem(palavras, comecos):
    # verdadeiro se alguma palavra da pergunta começa com algum trecho (ex.: "termin" pega "termina")
    return any(p.startswith(c) for p in palavras for c in comecos)

def responder(evento, pergunta):
    palavras = _palavras(pergunta)
    atividades = list(evento.atividades.select_related('responsavel').order_by('horario_inicio'))

    # 1) a pergunta cita uma atividade? compara com as palavras do título
    melhor, pontos = None, 0
    for a in atividades:
        achou = len({w for w in _palavras(a.titulo) if len(w) > 3} & set(palavras))
        if achou > pontos:
            melhor, pontos = a, achou
    if melhor:
        inicio = timezone.localtime(melhor.horario_inicio)
        fim = timezone.localtime(melhor.horario_fim)
        if _tem(palavras, ['termin', 'fim', 'acab', 'encerr']):
            return f'"{melhor.titulo}" termina às {fim:%H:%M} do dia {fim:%d/%m}.'
        if _tem(palavras, ['onde', 'local', 'sala']):
            return f'"{melhor.titulo}" acontece em {evento.local}.'
        if _tem(palavras, ['quem', 'respons', 'ministr', 'apresent']):
            if melhor.responsavel:
                return f'{melhor.responsavel.nome} é o responsável por "{melhor.titulo}".'
            return f'Ainda não há responsável definido para "{melhor.titulo}".'
        texto = f'"{melhor.titulo}" ({melhor.get_tipo_display()}): dia {inicio:%d/%m}, das {inicio:%H:%M} às {fim:%H:%M}, em {evento.local}.'
        if melhor.responsavel:
            texto += f' Responsável: {melhor.responsavel.nome}.'
        return texto

    # 2) cumprimento curto
    if len(palavras) <= 3 and set(palavras) & {'oi', 'ola', 'bom', 'boa', 'ei'}:
        return f'Olá! Posso falar sobre o evento {evento.nome}. Pergunte sobre local, datas ou programação.'

    # 3) programação (lista as atividades)
    if _tem(palavras, ['program', 'agenda', 'atividade', 'cronograma', 'hoje']):
        lista = atividades
        quando = 'do evento'
        if 'hoje' in palavras:
            lista = [a for a in atividades if timezone.localtime(a.horario_inicio).date() == timezone.localdate()]
            quando = 'de hoje'
        if not lista:
            return (f'O organizador ainda não cadastrou atividades {quando}. '
                    f'O que já sei: o evento acontece de {evento.data_inicio:%d/%m/%Y} a {evento.data_fim:%d/%m/%Y}, em {evento.local}.')
        linhas = [f'{timezone.localtime(a.horario_inicio):%d/%m %H:%M} - {a.titulo}' for a in lista[:8]]
        return f'Programação {quando}:\n' + '\n'.join(linhas)

    # 4) local
    if _tem(palavras, ['onde', 'local', 'endereco', 'lugar', 'chegar']):
        return f'O evento acontece em {evento.local}.'

    # 5) datas
    if _tem(palavras, ['quando', 'data', 'comec', 'inicio', 'dia']):
        return f'O evento acontece de {evento.data_inicio:%d/%m/%Y} a {evento.data_fim:%d/%m/%Y}.'

    # 6) responsáveis
    if _tem(palavras, ['palestrante', 'responsave', 'quem']):
        nomes = sorted({a.responsavel.nome for a in atividades if a.responsavel})
        if not nomes:
            return 'Ainda não há responsáveis definidos.'
        return 'Responsáveis pelas atividades: ' + ', '.join(nomes) + '.'

    # 7) quantidade de inscritos
    if _tem(palavras, ['quant', 'inscrit', 'particip']):
        return f'Há {evento.participantes.count()} pessoa(s) inscrita(s) neste evento.'

    # 8) ingresso e inscrição
    if _tem(palavras, ['ingresso', 'qr', 'inscrev', 'inscricao', 'entrada']):
        return 'Para ver seu ingresso com QR Code, toque em "Ver meu ingresso" na página do evento e informe o e-mail da sua inscrição.'

    # 9) agradecimento e ajuda
    if _tem(palavras, ['obrigad', 'valeu', 'ajuda', 'help']):
        return 'Por nada! Pergunte sobre local, datas, programação, responsáveis ou ingresso.'

    # 10) não entendeu
    return 'Ainda não sei responder isso. Tente perguntar sobre local, datas, programação, responsáveis, ingresso ou uma atividade, por exemplo: "que horas termina o workshop?".'