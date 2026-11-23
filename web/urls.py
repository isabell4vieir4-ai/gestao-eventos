from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),  # página inicial
    path('entrar/', views.entrar_codigo, name='entrar'),  # participante digita o código
    path('e/<str:codigo>/', views.evento_publico, name='evento_publico'),  # evento visto pelo participante
    path('e/<str:codigo>/ingresso/', views.ingresso, name='ingresso'),  # ingresso com QR Code
    path('e/<str:codigo>/agenda.ics', views.agenda_ics, name='agenda_ics'),  # baixar agenda
    path('e/<str:codigo>/assistente/', views.assistente, name='assistente'),  # assistente do evento
    path('organizador/', views.painel_organizador, name='painel_organizador'),  # lista de eventos
    path('organizador/novo/', views.novo_evento, name='novo_evento'),  # formulário de novo evento
    path('organizador/evento/<int:evento_id>/', views.dashboard_evento, name='dashboard_evento'),  # visão geral do evento
    path('organizador/evento/<int:evento_id>/editar/', views.editar_evento, name='editar_evento'),  # editar evento
    path('organizador/evento/<int:evento_id>/excluir/', views.excluir_evento, name='excluir_evento'),  # confirmar e excluir
    path('organizador/evento/<int:evento_id>/programacao/', views.programacao, name='programacao'),  # lista de atividades
    path('organizador/evento/<int:evento_id>/programacao/nova/', views.nova_atividade, name='nova_atividade'),  # nova atividade
    path('organizador/evento/<int:evento_id>/participantes/', views.participantes, name='participantes'),  # inscritos do evento
    path('organizador/evento/<int:evento_id>/participantes/novo/', views.novo_participante, name='novo_participante'),  # novo participante
]