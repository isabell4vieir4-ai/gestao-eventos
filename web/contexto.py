# contexto.py — NOVO: manda para TODOS os templates a variável "google_ativo"
# (verdadeira só quando o login com Google está configurado), para mostrar ou esconder o botão
from django.conf import settings


def google(request):
    return {'google_ativo': 'allauth' in settings.INSTALLED_APPS}
