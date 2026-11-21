import secrets
from django.db import models
from eventos.models import Evento  # só LEMOS o model da colega, não alteramos

# letras e números sem O, 0, I e 1, para ninguém confundir ao digitar
ALFABETO = 'ABCDEFGHJKLMNPQRSTUVWXYZ23456789'

def gerar_codigo():
    # sorteia 6 caracteres do alfabeto (secrets é o sorteio seguro do Python)
    return ''.join(secrets.choice(ALFABETO) for _ in range(6))

class CodigoAcesso(models.Model):
    # 1 para 1: cada evento tem um único código
    evento = models.OneToOneField(Evento, on_delete=models.CASCADE, related_name='codigo_acesso')
    # unique=True: dois eventos nunca têm o mesmo código; blank=True: pode vir vazio, a gente gera
    codigo = models.CharField(max_length=8, unique=True, blank=True)

    def save(self, *args, **kwargs):
        # se ainda não tem código, gera um que não exista no banco
        if not self.codigo:
            novo = gerar_codigo()
            while CodigoAcesso.objects.filter(codigo=novo).exists():
                novo = gerar_codigo()
            self.codigo = novo
        super().save(*args, **kwargs)  # salva de verdade

    def __str__(self):
        # texto que aparece no admin
        return f'{self.evento} - {self.codigo}'
