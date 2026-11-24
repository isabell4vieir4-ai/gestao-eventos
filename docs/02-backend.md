# 2. Back-end e API

[← Voltar ao início](../README.md)

O back-end fica no app `eventos` e foi desenvolvido pela minha dupla. Ele define as tabelas principais e uma API REST. Descrevo aqui como funciona, porque a interface depende dele.

## Modelos (tabelas)

Arquivo: `eventos/models.py`.

| Modelo | Campos principais | Relações |
|---|---|---|
| `Evento` | nome, descrição, data de início, data de fim, local | Muitos-para-muitos com `Participante` |
| `Participante` | nome, e-mail (único), celular, tipo (estudante, convidado, palestrante, outro) | Pode se inscrever em vários eventos |
| `Atividade` | título, descrição, horário de início e fim, tipo (workshop, palestra, oficina, outro) | Pertence a um `Evento`; tem um `Participante` como responsável (opcional) |

Regras que o banco garante: o e-mail de um participante não se repete e, ao apagar um evento, suas atividades também são apagadas.

## Rotas da API

Arquivo: `eventos/urls.py`. Todas começam com `/api/`.

| Rota | Métodos | O que faz |
|---|---|---|
| `/api/eventos/` | GET, POST | Lista e cria eventos |
| `/api/eventos/<id>/` | GET, PUT, DELETE | Consulta, altera e apaga um evento |
| `/api/eventos/<id>/atividades/` | GET, POST | Atividades de um evento |
| `/api/eventos/<id>/participantes/` | GET, POST | Inscritos de um evento |
| `/api/eventos/<id>/dashboard/` | GET | Resumo do evento |
| `/api/atividades/` e `/api/atividades/<id>/` | GET, POST, PUT, DELETE | Gerencia atividades |
| `/api/atividades/<id>/responsavel/` | GET, PUT | Consulta e define o responsável por uma atividade |
| `/api/participantes/` e `/api/participantes/<id>/` | GET, POST, PUT, DELETE | Gerencia participantes |

## Autenticação com JWT

A API usa JWT (token). O fluxo é:

1. Envio meu usuário e senha para obter os tokens:

```
POST /api/token/
{ "username": "meu_usuario", "password": "SUA_SENHA" }
```

2. A resposta traz `access` (vale por pouco tempo) e `refresh` (renova o `access`).
3. Nas chamadas seguintes, envio o cabeçalho:

```
Authorization: Bearer <access>
```

4. Quando o `access` expira, troco por um novo em `POST /api/token/refresh/` enviando o `refresh`.

Por padrão toda a API exige token (`IsAuthenticated`). Nas rotas de listar/criar eventos e atividades, sem token só é permitida a leitura (GET).

## Banco de dados e migrações

As migrações ficam em `eventos/migrations/` e `web/migrations/`. Uma migração é um arquivo que descreve uma mudança nas tabelas. O comando `python manage.py migrate` aplica todas em ordem.

Quando altero um model, gero uma nova migração com:

```powershell
python manage.py makemigrations
```

e a envio ao GitHub junto com o código.

No ambiente de desenvolvimento o banco é o MySQL. Na publicação, o PostgreSQL do Render. O código é o mesmo nos dois.
