from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),  # página inicial
    path('organizador/', views.painel_organizador, name='painel_organizador'),  # lista de eventos
    path('organizador/novo/', views.novo_evento, name='novo_evento'),  # formulário de novo evento
    path('organizador/evento/<int:evento_id>/', views.dashboard_evento, name='dashboard_evento'),  # visão geral do evento
]