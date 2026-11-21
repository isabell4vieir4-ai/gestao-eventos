from datetime import date
from django.shortcuts import render, get_object_or_404, redirect
from eventos.models import Evento  # só LEMOS o model da colega, não alteramos
from .forms import EventoForm
from .models import CodigoAcesso

def home(request):
    # mostra a página inicial
    return render(request, 'web/home.html')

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
    return render(request, 'web/evento_dashboard.html', contexto)