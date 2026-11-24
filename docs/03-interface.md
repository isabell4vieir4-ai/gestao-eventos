# 3. Interface web

[← Voltar ao início](../README.md)

Desenvolvi a interface no app `web`, usando apenas Python, templates HTML do Django e CSS. Não utilizei JavaScript: cada ação do usuário é um formulário enviado ao servidor.

## Como uma tela funciona

```
endereço (URL)  →  view (Python)  →  template (HTML)
```

1. O navegador pede um endereço, por exemplo `/organizador/`.
2. `web/urls.py` encontra a view correspondente.
3. A view, em `web/views.py`, busca os dados no banco e escolhe o template.
4. O template, em `web/templates/web/`, recebe os dados e devolve o HTML.

## Arquivos

| Arquivo | Função |
|---|---|
| `web/models.py` | Tabelas da interface |
| `web/forms.py` | Formulários e validações |
| `web/views.py` | Lógica de cada tela |
| `web/urls.py` | Endereços das telas |
| `web/ferramentas.py` | QR Code, agenda, conflitos, orçamento e prontidão |
| `web/assistente.py` | Respostas do assistente |
| `web/templates/web/base.html` | Estrutura comum das páginas e todo o CSS |

Cada arquivo tem comentários explicando para que serve cada parte.

## Tabelas da interface

Mantive essas tabelas separadas do back-end (`eventos`), sem alterar seus modelos.

| Tabela | Guarda |
|---|---|
| `CodigoAcesso` | Código de 6 caracteres do evento |
| `VagasEvento` | Limite de vagas (0 = sem limite) |
| `DonoEvento` | Quem criou o evento |
| `MembroEquipe` | Equipe organizadora |
| `Tarefa` | Itens do checklist |
| `PrevisaoOrcamento` e `Lancamento` | Valor previsto e gastos por categoria |
| `Fornecedor` | Fornecedores, valores e vencimentos |
| `CheckIn` | Presença dos participantes |

## Telas de entrada

Têm dois painéis: à esquerda a apresentação do sistema, à direita o formulário. Duas abas separam os perfis.

| Endereço | Tela |
|---|---|
| `/` | Login do organizador (usuário e senha ou Google) |
| `/participante/` | "Já tenho um código" ou "Quero me inscrever" |
| `/entrar/` | Entrar com o código do evento |
| `/inscricao/` | Inscrição do participante |

## Painel do organizador

Exige login. Cada organizador vê somente os eventos que criou.

| Menu | Endereço | Função |
|---|---|---|
| Meus eventos | `/organizador/` | Lista de eventos |
| Visão geral | `/organizador/evento/<id>/` | Métricas, prontidão e alertas |
| Programação | `.../programacao/` | Atividades por dia |
| Checklist | `.../checklist/` | Tarefas por grupo |
| Orçamento | `.../orcamento/` | Previsto, gasto e saldo |
| Check-in | `.../checkin/` | Presença dos inscritos |
| Participantes | `.../participantes/` | Inscritos e código de acesso |
| Equipe | `.../equipe/` | Membros e tarefas |
| Fornecedores | `.../fornecedores/` | Valores e vencimentos |

## Telas do participante

| Endereço | Tela |
|---|---|
| `/e/<codigo>/` | Página do evento e programação |
| `/e/<codigo>/ingresso/` | Ingresso com QR Code |
| `/e/<codigo>/agenda.ics` | Download da agenda |
| `/e/<codigo>/assistente/` | Assistente do evento |

Um botão flutuante no canto da tela leva ao assistente.

## CSS

Todo o CSS está em `base.html`, em seções comentadas. Cores e fontes ficam em variáveis no início, o que permite mudar o visual em um só lugar. Escrevi primeiro para o celular, e o ajuste para telas largas fica por último, em `@media (min-width: 800px)`.
