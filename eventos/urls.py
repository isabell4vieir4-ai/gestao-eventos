from django.urls import path
from . import views

urlpatterns = [
    # ==========================================
    # ROTAS CRUD BÁSICAS (Semana 2)
    # ==========================================
    
    # Rotas Eventos e Atividades
    path("eventos/", views.listar_criar_eventos, name="listar_criar_eventos"),
    path("eventos/<int:id>/", views.detalhar_evento, name="detalhar_evento"),
    
    path("atividades/", views.listar_criar_atividades, name="listar_criar_atividades"),
    path("atividades/<int:id>/", views.detalhar_atividade, name="detalhar_atividade"),

    # Rotas Participantes
    path("participantes/", views.listar_criar_participantes, name="listar_criar_participantes"),
    path("participantes/<int:id>/", views.detalhar_participante, name="detalhar_participante"),


    # ==========================================
    # ROTAS DE RELACIONAMENTO (Semana 3)
    # ==========================================

    # Rotas de Relacionamento - Frente A
    path("eventos/<int:id>/atividades/", views.evento_atividades, name="evento_atividades"),
    path("atividades/<int:id>/responsavel/", views.atividade_responsavel, name="atividade_responsavel"),

    # Rotas de Relacionamento e Dashboard - Frente B
    path("eventos/<int:id>/participantes/", views.evento_participantes, name="evento_participantes"),
    path("eventos/<int:id>/dashboard/", views.evento_dashboard, name="evento_dashboard"),
]