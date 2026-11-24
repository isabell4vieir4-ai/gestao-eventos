# 5. Login com Google

[← Voltar ao início](../README.md)

O sistema permite entrar com uma conta Google, sem remover o login por usuário e senha. Usei a biblioteca `django-allauth`.

## Como funciona

- Na aba **Organizador**, qualquer pessoa com conta Google pode entrar, criar seus eventos e gerenciá-los. Cada um vê apenas os próprios eventos.
- Na aba **Participante**, quem entra com o Google tem nome e e-mail preenchidos na inscrição. Mesmo logado, a inscrição exige o código do evento.
- O botão **Continuar com o Google** só aparece quando o servidor está configurado com as credenciais. Sem elas, o sistema se comporta como antes.

## Configuração

### 1. Criar as credenciais no Google

1. Acesse o Google Cloud Console e crie um projeto.
2. Em **APIs e serviços → Tela de consentimento OAuth**, escolha **Externo**, informe o nome do aplicativo e um e-mail de contato.
3. Publique o aplicativo. Em modo de teste, só entram os e-mails cadastrados como testadores.
4. Em **Credenciais → Criar credenciais → ID do cliente OAuth → Aplicativo da Web**, informe em **URIs de redirecionamento autorizados**:

```
https://SEU-ENDERECO.onrender.com/accounts/google/login/callback/
```

Para testar no computador, inclua também `http://127.0.0.1:8000/accounts/google/login/callback/`.

5. Copie o **ID do cliente** e a **Chave secreta**.

### 2. Informar as credenciais ao sistema

Defino duas variáveis de ambiente (no Render, em **Environment**):

```
GOOGLE_CLIENT_ID=<ID do cliente>
GOOGLE_CLIENT_SECRET=<chave secreta>
```

Em seguida, publico novamente. Para testar no computador, instalo a biblioteca com `pip install "django-allauth[socialaccount]"` e defino as mesmas variáveis antes de rodar o servidor.

## Decisões de segurança

- O cadastro por e-mail e senha do `allauth` fica fechado. Só se cria conta pelo Google.
- Se o e-mail do Google for igual ao de uma conta já existente, o sistema reconhece a mesma pessoa. Isso é seguro porque o Google confirma o e-mail e contas locais só são criadas pelo administrador.
- O botão envia um formulário `POST` com proteção CSRF, como exige o `allauth`.
- A chave secreta fica somente em variável de ambiente, nunca no código.

## Arquivos envolvidos

| Arquivo | Função |
|---|---|
| `config/settings.py` | Liga o `allauth` somente quando `GOOGLE_CLIENT_ID` existe |
| `web/adaptadores.py` | Regras de cadastro (fecha o e-mail/senha e abre o Google) |
| `web/contexto.py` | Informa aos templates se o Google está ativo |
| `web/urls.py` | Inclui as rotas `/accounts/...` |
| `web/templates/web/home.html` e `participante.html` | Botão "Continuar com o Google" |
