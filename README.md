# Gestão de Eventos

Sistema web para planejar e acompanhar eventos, desenvolvido como Projeto Integrador (prof. Tiago Segato). O projeto reúne uma **API** (back-end) e uma **interface web** (front-end) no mesmo repositório, feitas com Python e Django.

## O que o sistema faz

- **Organizador:** cria eventos, monta a programação por dia, acompanha checklist, orçamento, fornecedores, equipe, inscritos e check-in.
- **Participante:** entra com o código do evento, se inscreve, vê a programação, recebe o ingresso com QR Code, baixa a agenda e conversa com o assistente do evento.

## Documentação

Cada tema está em um arquivo separado. Clique para abrir.

| Tema | Conteúdo |
|---|---|
| [1. Ambiente e instalação](docs/01-ambiente.md) | Ferramentas, instalação, banco de dados e como rodar no computador |
| [2. Back-end e API](docs/02-backend.md) | Modelos, banco de dados, rotas da API e autenticação JWT |
| [3. Interface web](docs/03-interface.md) | Estrutura do app `web`, rotas, telas do organizador e do participante |
| [4. Funcionalidades](docs/04-funcionalidades.md) | Regras de negócio: vagas, conflitos, prontidão, orçamento, ingresso, agenda e assistente |
| [5. Login com Google](docs/05-login-google.md) | Como o login com Google funciona e como configurá-lo |
| [6. Publicação no Render](docs/06-publicacao-render.md) | Como colocar o sistema no ar |

## Visão geral da estrutura

```
gestao-eventos/
├── config/            configurações do Django (settings.py, urls.py)
├── eventos/           back-end: modelos e API (Evento, Atividade, Participante)
├── web/               front-end: telas, formulários e regras da interface
│   ├── templates/web/ páginas HTML
│   ├── models.py      tabelas da interface (vagas, equipe, tarefas, orçamento...)
│   ├── views.py       lógica de cada tela
│   └── urls.py        endereços das telas
├── docs/              documentação
├── manage.py          comando principal do Django
├── requirements.txt   dependências para publicação
├── build.sh           passos executados a cada publicação
└── render.yaml        configuração do Render
```

## Tecnologias

Python, Django, Django REST Framework, JWT (SimpleJWT), MySQL (desenvolvimento) e PostgreSQL (publicação), HTML e CSS puros, sem JavaScript, QR Code com a biblioteca `segno` e login com Google via `django-allauth`.
