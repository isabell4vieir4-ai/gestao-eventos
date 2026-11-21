from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),  # página inicial
    path('organizador/', views.painel_organizador, name='painel_organizador'),  # painel do organizador
]