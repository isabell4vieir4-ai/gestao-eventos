# 6. Publicação no Render

[← Voltar ao início](../README.md)

O Render hospeda o sistema na internet. O plano gratuito é suficiente para apresentação, com dois limites: o site "dorme" após cerca de 15 minutos sem acesso (o primeiro acesso seguinte demora cerca de um minuto) e o banco gratuito é apagado depois de aproximadamente 30 dias.

## Arquivos de publicação

| Arquivo | Função |
|---|---|
| `requirements.txt` | Lista de bibliotecas que o Render instala |
| `build.sh` | Passos executados a cada publicação |
| `render.yaml` | Descreve o site e o banco para o Render |

O `build.sh` executa, em ordem: instalar as bibliotecas, juntar os arquivos de estilo (`collectstatic`), aplicar as migrações (`migrate`) e criar o administrador, se as variáveis existirem.

## Ajustes no `settings.py`

Valem somente no Render (variável `RENDER`) ou quando a variável correspondente existe. No computador, nada muda.

- `SECRET_KEY` lida de variável de ambiente.
- `DEBUG` desligado.
- Endereço do site liberado em `ALLOWED_HOSTS` e `CSRF_TRUSTED_ORIGINS`.
- Banco PostgreSQL a partir de `DATABASE_URL`.
- WhiteNoise para servir o CSS do painel `/admin/`.

## Passo a passo

1. **Criar o banco:** no Render, **New → PostgreSQL**, plano **Free**, região igual à do site. Ao terminar, copiar o **Internal Database URL**.
2. **Criar o site:** **New → Web Service**, conectar o repositório do GitHub e preencher:

| Campo | Valor |
|---|---|
| Build Command | `./build.sh` |
| Start Command | `gunicorn config.wsgi:application` |
| Plano | Free |

3. **Variáveis de ambiente** (**Environment**):

| Chave | Valor |
|---|---|
| `PYTHON_VERSION` | `3.13.5` |
| `SECRET_KEY` | gerada pelo botão **Generate** |
| `DATABASE_URL` | Internal Database URL do banco |
| `DJANGO_SUPERUSER_USERNAME` | usuário do administrador |
| `DJANGO_SUPERUSER_EMAIL` | e-mail do administrador |
| `DJANGO_SUPERUSER_PASSWORD` | senha do administrador |

4. Tocar em **Deploy web service**. Cada novo envio ao GitHub gera uma nova publicação automaticamente.

Também é possível usar **New → Blueprint**, que lê o `render.yaml` e cria o site e o banco de uma vez.

## Problemas comuns

| Mensagem | Causa e solução |
|---|---|
| `Error loading MySQLdb module` | A variável `DATABASE_URL` não existe ou tem nome errado |
| Erro 500 ao salvar | Falta aplicar uma migração; ver o final do **Logs** |
| `relation ... already exists` | O banco tem tabelas sem registro de migração; apagar o banco e recriá-lo resolve |
| `redirect_uri_mismatch` no Google | O endereço de redirecionamento no Google não é idêntico ao do site |
| Não consigo entrar | O administrador só é criado se as três variáveis `DJANGO_SUPERUSER_...` existirem |
