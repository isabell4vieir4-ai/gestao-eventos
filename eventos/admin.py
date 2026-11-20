from django.contrib import admin
from .models import Evento, Atividade, Participante

admin.site.register(Evento)
admin.site.register(Atividade)
admin.site.register(Participante)
