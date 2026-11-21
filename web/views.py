from django.shortcuts import render
from eventos.models import Evento  # só LEMOS o model da colega, não alteramos


def home(request):
    # mostra a página inicial
    return render(request, 'web/home.html')


def painel_organizador(request):
    # busca os eventos no banco, do mais próximo ao mais distante
    eventos = Evento.objects.order_by('data_inicio')
    # o dicionário {'eventos': eventos} entrega a lista para o HTML
    return render(request, 'web/organizador_painel.html', {'eventos': eventos})