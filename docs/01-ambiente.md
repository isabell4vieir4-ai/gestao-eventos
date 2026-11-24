# 1. Ambiente e instalação

[← Voltar ao início](../README.md)

Neste documento descrevo o que é necessário para rodar o projeto no computador e os comandos que utilizei.

## Requisitos

| Ferramenta | Para que serve |
|---|---|
| Python 3.12 ou superior | Linguagem do projeto |
| Git | Baixar e versionar o código |
| MySQL 8.4 | Banco de dados usado no desenvolvimento |
| VS Code | Editor de código |

## 1. Baixar o projeto

```powershell
git clone https://github.com/isabell4vieir4-ai/gestao-eventos.git
cd gestao-eventos
```

- `git clone` copia o repositório do GitHub para o computador.
- `cd` entra na pasta criada.

## 2. Criar o ambiente virtual e instalar as dependências

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
pip install mysqlclient
```

- `py -m venv .venv` cria uma pasta `.venv` com uma instalação isolada do Python, para as bibliotecas deste projeto não se misturarem com as de outros.
- `Activate.ps1` ativa esse ambiente. O prompt passa a mostrar `(.venv)`.
- `pip install -r requirements.txt` instala as bibliotecas listadas no arquivo.
- `mysqlclient` é o conector do Django com o MySQL. Ele fica fora do `requirements.txt` porque a publicação usa PostgreSQL.

O projeto também possui `pyproject.toml` e `uv.lock`, usados pela ferramenta `uv` (`uv sync`), que é uma alternativa ao `pip`.

## 3. Configurar o banco de dados

No MySQL, criei o banco e o usuário usados pelo projeto:

```sql
CREATE DATABASE gest_eventos CHARACTER SET utf8mb4;
CREATE USER 'evento'@'localhost' IDENTIFIED BY 'SUA_SENHA';
GRANT ALL PRIVILEGES ON gest_eventos.* TO 'evento'@'localhost';
```

No bloco `DATABASES` de `config/settings.py` ficam o nome do banco, o usuário e a senha. Ajuste esses valores para os do seu MySQL (`SUA_SENHA` é a senha que você definiu).

## 4. Criar as tabelas

```powershell
python manage.py migrate
```

Esse comando lê as migrações (arquivos que descrevem as tabelas) e cria as tabelas no banco.

## 5. Criar o usuário administrador

```powershell
python manage.py createsuperuser
```

O comando pergunta usuário, e-mail e senha. Esse usuário entra na aba **Organizador** do site e no painel `/admin/`.

## 6. Rodar o sistema

```powershell
python manage.py runserver
```

Depois abro `http://127.0.0.1:8000/` no navegador. Para parar, uso `Ctrl + C`.

## Variáveis de ambiente

O sistema funciona sem nenhuma variável no computador. No servidor de publicação elas controlam o comportamento:

| Variável | Para que serve |
|---|---|
| `SECRET_KEY` | Chave secreta do Django |
| `DATABASE_URL` | Endereço do banco PostgreSQL |
| `RENDER` | Existe só no Render e liga as configurações de publicação |
| `GOOGLE_CLIENT_ID`, `GOOGLE_CLIENT_SECRET` | Credenciais do login com Google |
| `DJANGO_SUPERUSER_USERNAME`, `DJANGO_SUPERUSER_EMAIL`, `DJANGO_SUPERUSER_PASSWORD` | Criam o administrador na publicação |

Nunca coloco senhas e chaves no código nem no GitHub.
