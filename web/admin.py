from django.contrib import admin
from .models import CodigoAcesso

# mostra a tabela no /admin, para criarmos códigos de teste
admin.site.register(CodigoAcesso)
