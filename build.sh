#!/usr/bin/env bash
# build.sh — roda a cada deploy no Render: instala, junta o CSS e cria as tabelas
set -o errexit
pip install -r requirements.txt
python manage.py collectstatic --no-input
# cria as migrações das tabelas novas do app web (equipe, tarefas, orçamento, check-in, vagas...) e depois aplica
python manage.py makemigrations web --no-input
python manage.py migrate
# cria o organizador sozinho se as variáveis DJANGO_SUPERUSER_USERNAME, DJANGO_SUPERUSER_EMAIL e DJANGO_SUPERUSER_PASSWORD existirem no Render (se já existe, só ignora)
python manage.py createsuperuser --noinput || true
