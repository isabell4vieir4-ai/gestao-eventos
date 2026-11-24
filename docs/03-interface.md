# 3. Interface web

[← Voltar ao início](../README.md)

Desenvolvi a interface no app `web`, utilizando Python, templates HTML do Django e CSS. Nela ficam as telas do organizador e do participante, os formulários e as regras de cada tela. A interface usa os modelos do back-end (`eventos`) para ler e gravar eventos, atividades e participantes.

## 1. Como uma tela funciona

```
endereço (URL)  →  view (Python)  →  template (HTML)
```

1. O navegador pede um endereço, por exemplo `/organizador/`.
2. O arquivo `web/urls.py` descobre qual view atende esse endereço.
3. A view, em `web/views.py`, busca os dados no banco e escolhe o template.
4. O template, em `web/templates/web/`, recebe os dados e monta o HTML exibido ao usuário.

Quando o usuário preenche um formulário, o navegador envia os dados à mesma view (método POST). A view valida, grava no banco e redireciona para a tela seguinte. O redirecionamento evita que a informação seja gravada duas vezes se a página for atualizada.

## 2. Arquivos do app `web`

| Arquivo | Para que serve |
|---|---|
| `models.py` | Define as tabelas da interface (ver seção 3) |
| `forms.py` | Define os formulários e valida os dados digitados, por exemplo impedir que o fim de uma atividade seja antes do início |
| `views.py` | Contém a lógica de cada tela: busca os dados, aplica as regras e devolve a página |
| `urls.py` | Liga cada endereço à sua view e dá um nome a cada rota |
| `ferramentas.py` | Funções de apoio: geração do QR Code e da agenda, detecção de conflitos, cálculo do orçamento e da prontidão |
| `assistente.py` | Regras de resposta do assistente do evento |
| `templates/web/base.html` | Estrutura comum a todas as páginas e todo o CSS do sistema |

Em todos os arquivos há comentários explicando a finalidade de cada trecho.

## 3. Tabelas da interface

Criei estas tabelas em `web/models.py`, separadas do back-end, para que a interface evolua sem alterar os modelos de `eventos`. Todas se ligam ao evento: ao excluí-lo, os dados relacionados também são removidos.

| Tabela | O que guarda | Por que existe |
|---|---|---|
| `CodigoAcesso` | Código de 6 caracteres de cada evento | É a forma de acesso do participante, que não possui conta |
| `VagasEvento` | Limite de vagas (0 = sem limite) | Permite fechar as inscrições quando o evento lota |
| `DonoEvento` | Usuário que criou o evento | Cada organizador vê somente os seus eventos |
| `MembroEquipe` | Nome e função de cada membro | Responsáveis pelas tarefas do checklist |
| `Tarefa` | Título, grupo, responsável, prazo e se está concluída | Checklist de preparação do evento |
| `PrevisaoOrcamento` | Valor previsto por categoria | Base de comparação do orçamento |
| `Lancamento` | Gastos realizados, com categoria, valor e data | Soma o que já foi gasto |
| `Fornecedor` | Empresa contratada, valor, vencimento e situação | Controle de pagamentos |
| `CheckIn` | Participante, evento e horário | Registro de presença, uma vez por pessoa |

## 4. Telas de entrada

As telas de entrada têm dois painéis: à esquerda, a apresentação do sistema; à direita, o formulário. Esse layout está em um único template (`entrada_base.html`), reaproveitado pelas outras telas. Duas abas, **Organizador** e **Participante**, separam os dois perfis.

| Endereço | Tela | Como funciona |
|---|---|---|
| `/` | Login do organizador | Usa o `LoginView` do Django, que valida usuário e senha e cria a sessão. Também aceita a conta Google |
| `/participante/` | Área do participante | Oferece "Já tenho um código" e "Quero me inscrever" |
| `/entrar/` | Entrar com código | Procura o código no banco e abre a página do evento |
| `/inscricao/` | Inscrição | Cadastra a pessoa e a inscreve no evento, respeitando o limite de vagas |

## 5. Painel do organizador

O painel exige login. Cada organizador acessa apenas os eventos que criou: uma função auxiliar (`_meu_evento`) filtra o evento pelo usuário logado em todas as telas. Se o evento for de outra pessoa, o sistema responde "página não encontrada". O administrador do sistema vê todos os eventos.

Todas as telas do painel herdam de `painel_base.html`, que contém o menu lateral e o botão de sair.

| Menu | Endereço | O que o organizador faz |
|---|---|---|
| Meus eventos | `/organizador/` | Vê seus eventos, com status, código e inscritos |
| Visão geral | `/organizador/evento/<id>/` | Acompanha métricas, prontidão e alertas |
| Programação | `.../programacao/` | Cadastra e edita atividades; as abas separam os dias e conflitos de horário aparecem em vermelho |
| Checklist | `.../checklist/` | Cria tarefas por grupo, define prazo e marca como concluídas |
| Orçamento | `.../orcamento/` | Define o valor previsto por categoria e registra os gastos |
| Check-in | `.../checkin/` | Busca o participante pelo nome e confirma a presença |
| Participantes | `.../participantes/` | Consulta inscritos, situação do check-in e código de acesso |
| Equipe | `.../equipe/` | Cadastra os membros e vê quantas tarefas cada um possui |
| Fornecedores | `.../fornecedores/` | Controla valores e vencimentos e marca pagamentos |

## 6. Telas do participante

| Endereço | Tela | Como funciona |
|---|---|---|
| `/e/<codigo>/` | Página do evento | Mostra data, local e a programação separada por dia |
| `/e/<codigo>/ingresso/` | Ingresso | Pede o e-mail da inscrição e exibe o ingresso com QR Code |
| `/e/<codigo>/agenda.ics` | Agenda | Baixa um arquivo de calendário com as atividades |
| `/e/<codigo>/assistente/` | Assistente | Responde perguntas sobre o evento |

Um botão flutuante no canto da tela dá acesso rápido ao assistente.

## 7. CSS

Todo o CSS está em `base.html`, dividido em seções comentadas (cores, topo, painel, formulários, telas de entrada e assim por diante).

- As cores e as fontes ficam em variáveis no início do arquivo, o que permite alterar o visual em um só lugar.
- Escrevi primeiro as regras para celular. O ajuste para telas largas fica por último, em `@media (min-width: 800px)`, para sobrescrever as regras anteriores.
- O anel de porcentagem da prontidão e as barras de progresso usam apenas CSS: a porcentagem é enviada pelo template como uma variável.
