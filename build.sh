#!/usr/bin/env bash
# build.sh — roda a cada deploy no Render: instala, junta o CSS e cria as tabelas
set -o errexit
pip install -r requirements.txt
python manage.py collectstatic --no-input

# LIMPEZA ÚNICA (pode ser apagada depois): nos deploys anteriores as tabelas do app web foram criadas por
# migrações geradas na hora, com outro nome. Se o banco ainda tiver esse registro antigo, apaga essas
# tabelas de teste e o registro, para a migração guardada no projeto (0002_tabelas_novas) criar tudo certo.
python manage.py shell -c "
from django.db import connection
c = connection.cursor()
c.execute('select to_regclass(%s)', ['django_migrations'])
if c.fetchone()[0]:
    c.execute(\"select name from django_migrations where app = 'web'\")
    nomes = [r[0] for r in c.fetchall()]
    if any(n not in ('0001_initial', '0002_tabelas_novas') for n in nomes):
        for t in ['web_donoevento', 'web_fornecedor', 'web_lancamento', 'web_membroequipe', 'web_tarefa', 'web_vagasevento', 'web_checkin', 'web_previsaoorcamento']:
            c.execute('drop table if exists ' + t + ' cascade')
        c.execute(\"delete from django_migrations where app = 'web' and name <> '0001_initial'\")
        print('Limpeza das tabelas antigas feita.')
"

python manage.py migrate
# avisa no log (sem derrubar o deploy) se algum model mudou e ainda não tem migração guardada
python manage.py makemigrations --check --dry-run || echo "AVISO: há mudanças nos models sem migração."
# cria o organizador sozinho se as variáveis DJANGO_SUPERUSER_USERNAME, DJANGO_SUPERUSER_EMAIL e DJANGO_SUPERUSER_PASSWORD existirem no Render (se já existe, só ignora)
python manage.py createsuperuser --noinput || true
# cria um evento de exemplo completo para quem ainda não tem nenhum evento (não duplica nos próximos deploys)
python manage.py criar_exemplo || true
