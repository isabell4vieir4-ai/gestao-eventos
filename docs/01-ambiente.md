# 1. Ambiente e criação do projeto

[← Voltar ao início](../README.md)

Neste documento descrevo, passo a passo, como montei o projeto do zero no VS Code: instalação das ferramentas, criação do ambiente, do projeto Django, dos apps e do banco de dados. Os comandos são para Windows (PowerShell).

## 1. Ferramentas instaladas

| Ferramenta | Para que serve |
|---|---|
| Python 3.12 ou superior | Linguagem do projeto. Na instalação, marquei **Add Python to PATH** |
| VS Code | Editor de código |
| Git | Controle de versão e envio do código ao GitHub |
| MySQL 8.4 | Banco de dados usado no desenvolvimento |

Para conferir se tudo foi instalado, abri um terminal e rodei:

```powershell
python --version
git --version
mysql --version
```

Cada comando mostra a versão instalada. Se aparecer erro, a ferramenta não está instalada ou não está no PATH.

## 2. Criar a pasta e abrir no VS Code

```powershell
mkdir gestao-eventos
cd gestao-eventos
code .
```

- `mkdir` cria a pasta do projeto.
- `cd` entra nela.
- `code .` abre a pasta no VS Code.

Dentro do VS Code abri o terminal em **Terminal → New Terminal** (atalho `Ctrl + '`). Todos os comandos seguintes são digitados nele.

## 3. Iniciar o Git

```powershell
git init
```

Cria o repositório Git local, que passa a registrar o histórico do projeto.

## 4. Criar o ambiente virtual

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

- `python -m venv .venv` cria a pasta `.venv`, uma instalação isolada do Python só para este projeto. Assim, as bibliotecas não se misturam com as de outros projetos.
- `Activate.ps1` ativa esse ambiente. O terminal passa a mostrar `(.venv)` no começo da linha.

Se o PowerShell bloquear a ativação por política de execução, libero para o meu usuário:

```powershell
Set-ExecutionPolicy -Scope CurrentUser RemoteSigned
```

No VS Code, também selecionei o interpretador do projeto em **Ctrl + Shift + P → Python: Select Interpreter → .venv**.

## 5. Instalar as bibliotecas

```powershell
pip install django djangorestframework djangorestframework-simplejwt python-dotenv segno mysqlclient
```

| Biblioteca | Função |
|---|---|
| `django` | Framework do projeto |
| `djangorestframework` | Criação da API REST |
| `djangorestframework-simplejwt` | Autenticação por token (JWT) |
| `python-dotenv` | Leitura de variáveis do arquivo `.env` |
| `segno` | Geração do QR Code do ingresso |
| `mysqlclient` | Conexão do Django com o MySQL |

Depois, registrei as versões em um arquivo para o projeto poder ser reproduzido:

```powershell
pip freeze > requirements.txt
```

## 6. Criar o projeto Django e os apps

```powershell
django-admin startproject config .
python manage.py startapp eventos
python manage.py startapp web
```

- `startproject config .` cria o projeto, com as configurações na pasta `config`. O ponto final faz o projeto ficar na pasta atual.
- `startapp eventos` cria o app do back-end (modelos e API).
- `startapp web` cria o app da interface (telas).

Em `config/settings.py`, adicionei os apps à lista `INSTALLED_APPS`:

```python
INSTALLED_APPS = [
    # ... apps padrão do Django ...
    'rest_framework',
    'rest_framework_simplejwt',
    'eventos',
    'web',
]
```

## 7. Criar o banco de dados

No MySQL (pelo MySQL Workbench ou pelo terminal `mysql -u root -p`), executei:

```sql
CREATE DATABASE gest_eventos CHARACTER SET utf8mb4;
CREATE USER 'evento'@'localhost' IDENTIFIED BY 'SUA_SENHA';
GRANT ALL PRIVILEGES ON gest_eventos.* TO 'evento'@'localhost';
```

- Cria o banco, um usuário exclusivo do projeto e dá a ele permissão apenas sobre esse banco.
- `SUA_SENHA` é a senha que escolhi. Ela não deve ser publicada no GitHub.

Depois, configurei o bloco `DATABASES` em `config/settings.py`:

```python
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.mysql',
        'NAME': 'gest_eventos',
        'USER': 'evento',
        'PASSWORD': 'SUA_SENHA',
        'HOST': '127.0.0.1',
        'PORT': '3306',
    }
}
```

## 8. Arquivo .gitignore

Criei o arquivo `.gitignore` na raiz, para o Git ignorar o que não deve ir ao GitHub:

```
.venv/
.env
__pycache__/
db.sqlite3
```

- `.venv/` é o ambiente virtual, que cada computador cria para si.
- `.env` guarda senhas e chaves.
- `__pycache__/` são arquivos temporários do Python.

## 9. Criar as tabelas e o administrador

Com os modelos criados (ver [Back-end e API](02-backend.md)), rodei:

```powershell
python manage.py makemigrations
python manage.py migrate
python manage.py createsuperuser
```

- `makemigrations` gera os arquivos de migração, que descrevem as tabelas.
- `migrate` aplica as migrações e cria as tabelas no banco. Também cria as tabelas internas do Django (usuários, sessões).
- `createsuperuser` pergunta usuário, e-mail e senha do administrador, que entra na aba **Organizador** do site e no painel `/admin/`.

## 10. Rodar o sistema

```powershell
python manage.py runserver
```

Abri `http://127.0.0.1:8000/` no navegador. Para parar o servidor, uso `Ctrl + C`.

## 11. Enviar o projeto ao GitHub

Criei um repositório vazio no GitHub e, no terminal:

```powershell
git add .
git commit -m "Primeira versão"
git branch -M main
git remote add origin https://github.com/SEU_USUARIO/gestao-eventos.git
git push -u origin main
```

- `git add .` seleciona os arquivos para o registro (o `.gitignore` deixa de fora os que não devem ir).
- `git commit -m` registra uma versão, com uma mensagem curta.
- `git branch -M main` nomeia a linha principal como `main`.
- `git remote add origin` liga a pasta ao repositório do GitHub.
- `git push -u origin main` envia o código.

Nas alterações seguintes, repito `git add`, `git commit` e `git push`.

## 12. Baixar o projeto em outro computador

```powershell
git clone https://github.com/SEU_USUARIO/gestao-eventos.git
cd gestao-eventos
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
pip install mysqlclient
python manage.py migrate
python manage.py runserver
```

O `mysqlclient` é instalado à parte porque o `requirements.txt` do repositório é usado também na publicação, que utiliza PostgreSQL (ver [Publicação no Render](06-publicacao-render.md)).

## Variáveis de ambiente

O sistema funciona sem nenhuma variável no computador. No servidor de publicação elas controlam o comportamento:

| Variável | Para que serve |
|---|---|
| `SECRET_KEY` | Chave secreta do Django |
| `DATABASE_URL` | Endereço do banco PostgreSQL |
| `RENDER` | Existe só no Render e liga as configurações de publicação |
| `GOOGLE_CLIENT_ID`, `GOOGLE_CLIENT_SECRET` | Credenciais do login com Google |
| `DJANGO_SUPERUSER_USERNAME`, `DJANGO_SUPERUSER_EMAIL`, `DJANGO_SUPERUSER_PASSWORD` | Criam o administrador na publicação |

Senhas e chaves nunca vão no código nem no GitHub.
