# 5. Login com Google

[← Voltar ao início](../README.md)

O sistema permite entrar com uma conta Google, sem remover o login por usuário e senha. Usei a biblioteca `django-allauth`, que cuida do protocolo OAuth 2.0 (a conversa segura entre o site e o Google).

## Como funciona

| Tela | O que o Google faz |
|---|---|
| **Organizador** | Qualquer pessoa com conta Google entra, cria seus eventos e gerencia só os próprios. |
| **Participante** | Nome e e-mail vêm preenchidos na inscrição. Mesmo logado, a inscrição exige o código do evento. |

O botão **Continuar com o Google** só aparece quando o servidor tem as credenciais. Sem elas, o sistema funciona como antes.

### Fluxo do login

| Passo | O que acontece |
|---|---|
| 1 | O usuário toca no botão. O formulário `POST` leva ao Google. |
| 2 | O Google mostra a escolha de conta e pede a permissão. |
| 3 | O Google devolve o usuário para `/accounts/google/login/callback/`. |
| 4 | O `allauth` cria a conta (ou reconhece a existente pelo e-mail) e inicia a sessão. |
| 5 | O sistema redireciona para `/organizador/` ou `/participante/`. |

## Configuração

### 1. Criar as credenciais no Google

1. Acesse o [Google Cloud Console](https://console.cloud.google.com) e crie um projeto.
2. Em **Google Auth Platform → Branding** (ou **Tela de consentimento OAuth**), escolha **Externo** e informe o nome do aplicativo (**Gestão de Eventos**) e um e-mail de contato.
3. Em **Público-alvo → Usuários de teste**, adicione os e-mails que vão testar. Em modo de teste, só eles conseguem entrar.
4. Em **Clientes → Criar cliente → Aplicativo da Web**, informe em **URIs de redirecionamento autorizados**:

| Ambiente | URI |
|---|---|
| Publicado | `https://SEU-SITE.onrender.com/accounts/google/login/callback/` |
| No computador | `http://127.0.0.1:8000/accounts/google/login/callback/` |

5. Copie o **ID do cliente** e a **Chave secreta**.

### 2. Informar as credenciais ao sistema

| Variável | Valor |
|---|---|
| `GOOGLE_CLIENT_ID` | ID do cliente |
| `GOOGLE_CLIENT_SECRET` | Chave secreta |

- **Publicado:** no Render, em **Environment → Add Environment Variable**. Ao salvar, o Render publica de novo.
- **No computador:** instalo a biblioteca e defino as variáveis no terminal antes de rodar o servidor.

```powershell
pip install "django-allauth[socialaccount]"
$env:GOOGLE_CLIENT_ID = "ID do cliente"
$env:GOOGLE_CLIENT_SECRET = "chave secreta"
python manage.py migrate
python manage.py runserver
```

O `migrate` cria as tabelas do `allauth` (`account` e `socialaccount`).

## Problemas comuns

| Mensagem | Causa e solução |
|---|---|
| `redirect_uri_mismatch` | A URI cadastrada no Google é diferente do site. Confira `https`, o nome e a `/` final. |
| `access_denied` / app não verificado | O e-mail não está em **Usuários de teste**. Adicione-o. |
| O botão não aparece | Faltam as variáveis no servidor ou o deploy ainda não terminou. |

## Decisões de segurança

- O cadastro por e-mail e senha do `allauth` fica fechado. Só se cria conta pelo Google.
- Se o e-mail do Google for igual ao de uma conta existente, o sistema reconhece a mesma pessoa. Isso é seguro porque o Google confirma o e-mail e as contas locais só são criadas pelo administrador.
- O botão envia um formulário `POST` com proteção CSRF, como exige o `allauth`.
- A chave secreta fica somente em variável de ambiente, nunca no código nem no GitHub.

## Arquivos envolvidos

| Arquivo | Função |
|---|---|
| `config/settings.py` | Liga o `allauth` somente quando `GOOGLE_CLIENT_ID` existe |
| `web/adaptadores.py` | Regras de cadastro (fecha o e-mail/senha e abre o Google) |
| `web/contexto.py` | Informa aos templates se o Google está ativo |
| `web/urls.py` | Inclui as rotas `/accounts/...` |
| `web/templates/web/home.html` e `participante.html` | Botão "Continuar com o Google" |
| `web/templates/web/base.html` | Estilo do botão e do símbolo do Google |
