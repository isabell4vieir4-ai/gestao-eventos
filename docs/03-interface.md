# 3. Interface web

[← Voltar ao início](../README.md)

A interface fica no app `web`. Foi feita apenas com Python, templates HTML do Django e CSS. Não há JavaScript.

## Como o Django monta uma tela

```
endereço (URL)  →  view (Python)  →  template (HTML)
```

1. O navegador pede um endereço, por exemplo `/organizador/`.
2. `web/urls.py` encontra a view correspondente.
3. A view em `web/views.py` busca os dados no banco e escolhe um template.
4. O template em `web/templates/web/` recebe os dados e devolve o HTML.

## Organização dos arquivos

| Arquivo | Função |
|---|---|
| `web/models.py` | Tabelas da interface (ver abaixo) |
| `web/forms.py` | Formulários e suas validações |
| `web/views.py` | Lógica de cada tela |
| `web/urls.py` | Endereços das telas |
| `web/ferramentas.py` | Funções de apoio: QR Code, agenda, conflitos, orçamento e prontidão |
| `web/assistente.py` | Respostas do assistente do evento |
| `web/templates/web/base.html` | Molde de todas as páginas e **todo o CSS** |

Em cada template há comentários dizendo para que serve cada parte.

### Tabelas da interface

Ficam em `web/models.py`. Mantive essas tabelas separadas dos modelos do back-end (`eventos`), para que a interface possa evoluir sem alterá-los.

| Tabela | Guarda |
|---|---|
| `CodigoAcesso` | Código de 6 caracteres de cada evento |
| `VagasEvento` | Limite de vagas (0 significa sem limite) |
| `DonoEvento` | Quem criou o evento |
| `MembroEquipe` | Equipe organizadora |
| `Tarefa` | Itens do checklist |
| `PrevisaoOrcamento` e `Lancamento` | Valor previsto e gastos por categoria |
| `Fornecedor` | Fornecedores, valores e vencimentos |
| `CheckIn` | Presença dos participantes |

## Telas de entrada

Têm dois painéis: à esquerda o texto do sistema, à direita o formulário. Duas abas separam os perfis.

| Endereço | Tela |
|---|---|
| `/` | Login do organizador (usuário e senha ou Google) |
| `/participante/` | Escolha entre "Já tenho um código" e "Quero me inscrever" |
| `/entrar/` | Entrar com o código do evento |
| `/inscricao/` | Inscrição do participante |

## Painel do organizador

O organizador precisa estar logado. Cada organizador vê somente os eventos que criou.

| Menu | Endereço | Função |
|---|---|---|
| Meus eventos | `/organizador/` | Lista de eventos com status, código e inscritos |
| Visão geral | `/organizador/evento/<id>/` | Métricas, prontidão, alertas e próximas tarefas |
| Programação | `.../programacao/` | Atividades por dia, com aviso de conflito |
| Checklist | `.../checklist/` | Tarefas por grupo, com prazo |
| Orçamento | `.../orcamento/` | Previsto, gasto e saldo por categoria |
| Check-in | `.../checkin/` | Presença, com busca por nome |
| Participantes | `.../participantes/` | Inscritos, código de acesso e situação |
| Equipe | `.../equipe/` | Membros e suas tarefas |
| Fornecedores | `.../fornecedores/` | Valores, vencimentos e pagamentos |

## Telas do participante

| Endereço | Tela |
|---|---|
| `/e/<codigo>/` | Página do evento com a programação por dia |
| `/e/<codigo>/ingresso/` | Ingresso com QR Code (pede o e-mail da inscrição) |
| `/e/<codigo>/agenda.ics` | Baixa a agenda do evento |
| `/e/<codigo>/assistente/` | Conversa com o assistente |

Um botão flutuante no canto da tela leva ao assistente.

## CSS

Todo o CSS está em `base.html`, dividido em seções comentadas, com o código para computador sempre por último. As cores e fontes ficam em variáveis no início, o que permite mudar a identidade visual em um só lugar.
