#!/usr/bin/env bash
# build.sh — roda a cada deploy no Render: instala, junta o CSS e cria as tabelas
set -o errexit
pip install -r requirements.txt
python manage.py collectstatic --no-input
python manage.py migrate
