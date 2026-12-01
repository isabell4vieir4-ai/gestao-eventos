# =====================================================================
# urls.py — liga cada ENDEREÇO (URL) à sua view. O "name" é o apelido
# usado nos templates com {% url 'apelido' %}.
# NOVO = rota criada agora | (mantida) = já existia.
# =====================================================================
from django.conf import settings
from django.urls import include, path
from django.contrib.auth import views as auth_views
from django.contrib.auth.decorators import login_required
from . import views


def protegido(view):
    # só entra quem fez login; os outros voltam para a tela principal
    return login_required(view, login_url='home')


# prefixo repetido nas rotas do organizador (evita escrever tudo de novo)
EV = 'organizador/evento/<int:evento_id>/'

urlpatterns = [
    # ----- ENTRADA -----
    # (mantida) tela principal = login do organizador (lógica pronta do Django)
    path('', auth_views.LoginView.as_view(template_name='web/home.html', redirect_authenticated_user=True, next_page='painel_organizador'), name='home'),
    path('sair/', auth_views.LogoutView.as_view(next_page='home'), name='sair'),  # (mantida) encerra o login (só POST)
    path('criar-conta/', views.criar_conta, name='criar_conta'),  # NOVO: organizador cria a própria conta
    path('participante/', views.area_participante, name='area_participante'),  # NOVO: escolher entrar/inscrever
    path('entrar/', views.entrar_codigo, name='entrar'),  # (mantida) participante digita o código
    path('inscricao/', views.inscrever, name='inscricao'),  # NOVO: inscrição pelo participante
    path('inscricao/<str:codigo>/', views.inscrever, name='inscricao_codigo'),  # NOVO: já com o código preenchido

    # ----- PARTICIPANTE (mantidas) -----
    path('e/<str:codigo>/', views.evento_publico, name='evento_publico'),
    path('e/<str:codigo>/ingresso/', views.ingresso, name='ingresso'),
    path('e/<str:codigo>/agenda.ics', views.agenda_ics, name='agenda_ics'),
    path('e/<str:codigo>/assistente/', views.assistente, name='assistente'),

    # ----- ORGANIZADOR: eventos -----
    path('organizador/', protegido(views.painel_organizador), name='painel_organizador'),
    path('organizador/novo/', protegido(views.novo_evento), name='novo_evento'),
    path(EV, protegido(views.dashboard_evento), name='dashboard_evento'),
    path(EV + 'editar/', protegido(views.editar_evento), name='editar_evento'),
    path(EV + 'excluir/', protegido(views.excluir_evento), name='excluir_evento'),

    # ----- ORGANIZADOR: programação -----
    path(EV + 'programacao/', protegido(views.programacao), name='programacao'),
    path(EV + 'programacao/nova/', protegido(views.nova_atividade), name='nova_atividade'),
    path(EV + 'programacao/<int:atividade_id>/editar/', protegido(views.editar_atividade), name='editar_atividade'),  # NOVO
    path(EV + 'programacao/<int:atividade_id>/excluir/', protegido(views.excluir_atividade), name='excluir_atividade'),  # NOVO

    # ----- ORGANIZADOR: checklist (NOVO) -----
    path(EV + 'checklist/', protegido(views.checklist), name='checklist'),
    path(EV + 'checklist/nova/', protegido(views.nova_tarefa), name='nova_tarefa'),
    path(EV + 'checklist/<int:tarefa_id>/alternar/', protegido(views.alternar_tarefa), name='alternar_tarefa'),
    path(EV + 'checklist/<int:tarefa_id>/excluir/', protegido(views.excluir_tarefa), name='excluir_tarefa'),

    # ----- ORGANIZADOR: orçamento (NOVO) -----
    path(EV + 'orcamento/', protegido(views.orcamento), name='orcamento'),
    path(EV + 'orcamento/gasto/', protegido(views.novo_lancamento), name='novo_lancamento'),
    path(EV + 'orcamento/previsto/', protegido(views.editar_previsto), name='editar_previsto'),
    path(EV + 'orcamento/<int:lancamento_id>/excluir/', protegido(views.excluir_lancamento), name='excluir_lancamento'),

    # ----- ORGANIZADOR: check-in (NOVO) -----
    path(EV + 'checkin/', protegido(views.checkin), name='checkin'),

    # ----- ORGANIZADOR: participantes -----
    path(EV + 'participantes/', protegido(views.participantes), name='participantes'),
    path(EV + 'participantes/novo/', protegido(views.novo_participante), name='novo_participante'),
    path(EV + 'participantes/<int:participante_id>/remover/', protegido(views.remover_participante), name='remover_participante'),  # NOVO

    # ----- ORGANIZADOR: equipe (NOVO) -----
    path(EV + 'equipe/', protegido(views.equipe), name='equipe'),
    path(EV + 'equipe/novo/', protegido(views.novo_membro), name='novo_membro'),
    path(EV + 'equipe/<int:membro_id>/excluir/', protegido(views.excluir_membro), name='excluir_membro'),

    # ----- ORGANIZADOR: fornecedores (NOVO) -----
    path(EV + 'fornecedores/', protegido(views.fornecedores), name='fornecedores'),
    path(EV + 'fornecedores/novo/', protegido(views.novo_fornecedor), name='novo_fornecedor'),
    path(EV + 'fornecedores/<int:fornecedor_id>/pagar/', protegido(views.pagar_fornecedor), name='pagar_fornecedor'),
    path(EV + 'fornecedores/<int:fornecedor_id>/excluir/', protegido(views.excluir_fornecedor), name='excluir_fornecedor'),
]

# NOVO: rotas do login com Google (/accounts/google/login/ ...), só quando o allauth está ligado
if 'allauth' in settings.INSTALLED_APPS:
    urlpatterns += [path('accounts/', include('allauth.urls'))]
