from .assistente import responder
from datetime import date
from django.shortcuts import render, get_object_or_404, redirect
from django.http import HttpResponse
from eventos.models import Evento, Participante  # só LEMOS os models da colega, não alteramos
from .forms import EventoForm, AtividadeForm, ParticipanteForm
from .models import CodigoAcesso
from .ferramentas import gerar_qr, gerar_ics, calcular_painel

def home(request):
    # mostra a página inicial
    return render(request, 'web/home.html')

# ---------- ORGANIZADOR: eventos ----------

def painel_organizador(request):
    # busca os eventos no banco, do mais próximo ao mais distante
    eventos = Evento.objects.order_by('data_inicio')
    return render(request, 'web/organizador_painel.html', {'eventos': eventos})

def novo_evento(request):
    if request.method == 'POST':
        # o organizador enviou o formulário: confere se os dados estão certos
        form = EventoForm(request.POST)
        if form.is_valid():
            evento = form.save()  # grava o evento no banco
            CodigoAcesso.objects.create(evento=evento)  # gera o código de acesso sozinho
            return redirect('dashboard_evento', evento_id=evento.id)  # vai para a visão geral
    else:
        form = EventoForm()  # primeira visita: formulário vazio
    return render(request, 'web/evento_form.html', {'form': form})

def editar_evento(request, evento_id):
    evento = get_object_or_404(Evento, pk=evento_id)
    if request.method == 'POST':
        # instance=evento: o Django ATUALIZA este evento, em vez de criar outro
        form = EventoForm(request.POST, instance=evento)
        if form.is_valid():
            form.save()
            return redirect('dashboard_evento', evento_id=evento.id)
    else:
        form = EventoForm(instance=evento)  # formulário já preenchido com os dados atuais
    return render(request, 'web/evento_form.html', {'form': form, 'evento': evento, 'editando': True})

def excluir_evento(request, evento_id):
    evento = get_object_or_404(Evento, pk=evento_id)
    if request.method == 'POST':
        evento.delete()  # só apaga quando o organizador confirma (POST)
        return redirect('painel_organizador')
    # primeira visita: mostra a tela perguntando "tem certeza?"
    return render(request, 'web/evento_excluir.html', {'evento': evento})

def dashboard_evento(request, evento_id):
    # busca o evento pelo número; se não existir, mostra a página 404
    evento = get_object_or_404(Evento, pk=evento_id)
    hoje = date.today()
    # o status e os dias restantes saem das datas do evento
    if hoje < evento.data_inicio:
        status = 'Em breve'
        dias = (evento.data_inicio - hoje).days
    elif hoje <= evento.data_fim:
        status = 'Acontecendo agora'
        dias = 0
    else:
        status = 'Encerrado'
        dias = 0
    contexto = {
        'evento': evento,
        'status': status,
        'dias': dias,
        'total_participantes': evento.participantes.count(),  # N:N do evento
        'total_atividades': evento.atividades.count(),  # 1:N do evento
    }
    contexto.update(calcular_painel(evento))  # soma prontidão, alertas e gráficos ao que já existia
    return render(request, 'web/evento_dashboard.html', contexto)

# ---------- ORGANIZADOR: programação ----------

def programacao(request, evento_id):
    evento = get_object_or_404(Evento, pk=evento_id)
    # atividades do evento em ordem de horário; select_related traz o responsável junto
    atividades = evento.atividades.select_related('responsavel').order_by('horario_inicio')
    return render(request, 'web/evento_programacao.html', {'evento': evento, 'atividades': atividades})

def nova_atividade(request, evento_id):
    evento = get_object_or_404(Evento, pk=evento_id)
    if request.method == 'POST':
        form = AtividadeForm(request.POST)
        if form.is_valid():
            atividade = form.save(commit=False)  # monta a atividade, mas ainda não grava
            atividade.evento = evento  # liga ao evento da página (1:N)
            atividade.save()  # agora sim grava
            return redirect('programacao', evento_id=evento.id)
    else:
        form = AtividadeForm()
    return render(request, 'web/atividade_form.html', {'form': form, 'evento': evento})

# ---------- ORGANIZADOR: participantes ----------

def participantes(request, evento_id):
    evento = get_object_or_404(Evento, pk=evento_id)
    if request.method == 'POST':
        # inscrever alguém que já está cadastrado
        participante = get_object_or_404(Participante, pk=request.POST.get('participante'))
        evento.participantes.add(participante)  # liga os dois (N:N)
        return redirect('participantes', evento_id=evento.id)
    inscritos = evento.participantes.order_by('nome')  # quem já está no evento
    # cadastrados que ainda NÃO estão neste evento
    disponiveis = Participante.objects.exclude(eventos_inscritos=evento).order_by('nome')
    contexto = {'evento': evento, 'inscritos': inscritos, 'disponiveis': disponiveis}
    return render(request, 'web/evento_participantes.html', contexto)

def novo_participante(request, evento_id):
    evento = get_object_or_404(Evento, pk=evento_id)
    if request.method == 'POST':
        form = ParticipanteForm(request.POST)
        if form.is_valid():
            participante = form.save()  # cadastra a pessoa
            evento.participantes.add(participante)  # e já inscreve neste evento
            return redirect('participantes', evento_id=evento.id)
    else:
        form = ParticipanteForm()
    return render(request, 'web/participante_form.html', {'form': form, 'evento': evento})

# ---------- PARTICIPANTE ----------

def entrar_codigo(request):
    # tela onde o participante digita o código do evento
    erro = None
    if request.method == 'POST':
        codigo = request.POST.get('codigo', '').strip().upper()  # tira espaços e deixa em maiúsculas
        acesso = CodigoAcesso.objects.filter(codigo=codigo).first()  # procura o código no banco
        if acesso:
            return redirect('evento_publico', codigo=acesso.codigo)
        erro = 'Código não encontrado. Confira e tente de novo.'
    return render(request, 'web/entrar.html', {'erro': erro})

def evento_publico(request, codigo):
    # página do evento vista pelo participante (só leitura)
    acesso = get_object_or_404(CodigoAcesso.objects.select_related('evento'), codigo=codigo)
    evento = acesso.evento
    atividades = evento.atividades.select_related('responsavel').order_by('horario_inicio')
    return render(request, 'web/evento_publico.html', {'evento': evento, 'atividades': atividades})

def ingresso(request, codigo):
    # ingresso do participante: ele digita o e-mail com que foi inscrito
    acesso = get_object_or_404(CodigoAcesso.objects.select_related('evento'), codigo=codigo)
    evento = acesso.evento
    participante = None
    qr = None
    erro = None
    if request.method == 'POST':
        email = request.POST.get('email', '').strip()
        # procura, ENTRE os inscritos deste evento, alguém com esse e-mail
        participante = evento.participantes.filter(email__iexact=email).first()
        if participante:
            qr = gerar_qr(f'GE:{codigo}:{participante.id}')  # o QR guarda o evento e o participante
        else:
            erro = 'Este e-mail não está inscrito neste evento. Fale com o organizador.'
    dias = max((evento.data_inicio - date.today()).days, 0)
    contexto = {'evento': evento, 'codigo': codigo, 'participante': participante, 'qr': qr, 'erro': erro, 'dias': dias}
    return render(request, 'web/ingresso.html', contexto)

def agenda_ics(request, codigo):
    # baixa o arquivo de agenda do evento
    acesso = get_object_or_404(CodigoAcesso.objects.select_related('evento'), codigo=codigo)
    evento = acesso.evento
    atividades = evento.atividades.order_by('horario_inicio')
    resposta = HttpResponse(gerar_ics(evento, atividades), content_type='text/calendar; charset=utf-8')
    resposta['Content-Disposition'] = f'attachment; filename="evento-{codigo}.ics"'  # força o download
    return resposta

    
def assistente(request, codigo):
    # conversa com o assistente; o histórico fica guardado na sessão do navegador
    acesso = get_object_or_404(CodigoAcesso.objects.select_related('evento'), codigo=codigo)
    evento = acesso.evento
    chave = f'chat_{codigo}'
    historico = request.session.get(chave, [])
    if request.method == 'POST':
        pergunta = request.POST.get('pergunta', '').strip()
        if pergunta:
            historico.append({'autor': 'eu', 'texto': pergunta})
            historico.append({'autor': 'assistente', 'texto': responder(evento, pergunta)})
            request.session[chave] = historico[-12:]  # guarda só as últimas 12 mensagens
        return redirect('assistente', codigo=codigo)  # evita reenviar a pergunta ao atualizar a página
    return render(request, 'web/assistente.html', {'evento': evento, 'codigo': codigo, 'historico': historico})