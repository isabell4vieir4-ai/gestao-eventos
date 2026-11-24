# Configuração só para o meu computador (sem MySQL).
# Pega tudo do settings.py da colega e troca apenas o banco de dados.
from .settings import *  # traz todas as configurações do settings.py

# SQLite: o banco é um arquivo (db.sqlite3) na pasta do projeto
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.sqlite3',
        'NAME': BASE_DIR / 'db.sqlite3',  # BASE_DIR já vem do settings.py
    }
}