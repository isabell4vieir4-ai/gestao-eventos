from django.contrib import admin
from .models import (CodigoAcesso, VagasEvento, MembroEquipe, Tarefa,
                     PrevisaoOrcamento, Lancamento, Fornecedor, CheckIn, DonoEvento)

# mostra as tabelas no /admin, para consultar e corrigir dados à mão
admin.site.register(CodigoAcesso)
admin.site.register(VagasEvento)  # NOVO
admin.site.register(MembroEquipe)  # NOVO
admin.site.register(Tarefa)  # NOVO
admin.site.register(PrevisaoOrcamento)  # NOVO
admin.site.register(Lancamento)  # NOVO
admin.site.register(Fornecedor)  # NOVO
admin.site.register(CheckIn)  # NOVO
admin.site.register(DonoEvento)  # NOVO
