# 3. Interface web

[← Voltar ao início](../README.md)

A interface foi desenvolvida no app `web`, usando apenas Python, templates HTML do Django e CSS. Optei por não utilizar JavaScript: toda ação do usuário (marcar uma tarefa, fazer check-in, excluir uma atividade) é um formulário HTML enviado ao servidor, que processa o pedido e devolve a página atualizada. Essa escolha mantém o projeto simples de entender e de manter, e faz com que as regras de negócio fiquem concentradas em um único lugar, o código Python.

## 1. Como uma tela é construída

Cada página do sistema passa por três etapas:

```
endereço (URL)  →  view (Python)  →  template (HTML)
```

1. O navegador solicita um endereço, por exemplo `/organizador/`.
2. O arquivo `web/urls.py` identifica qual view atende esse endereço.
3. A view, em `web/views.py`, consulta o banco de dados e escolhe o template.
4. O template, em `web/templates/web/`, recebe os dados e monta o HTML devolvido ao navegador.

Um exemplo real é a tela de check-in. Primeiro, a rota:

```python
path(EV + 'checkin/', protegido(views.checkin), name='checkin'),
```

`EV` é o prefixo `organizador/evento/<int:evento_id>/`, repetido em todas as rotas de um evento, e `protegido(...)` exige que o organizador esteja autenticado. Em seguida, a view:

```python
def checkin(request, evento_id):
    evento = _meu_evento(request, evento_id)
    if request.method == 'POST':
        participante = get_object_or_404(evento.participantes, pk=request.POST.get('participante'))
        CheckIn.objects.get_or_create(evento=evento, participante=participante)
        return redirect('checkin', evento_id=evento.id)
    ...
```

Quando a página é aberta (método GET), a view apenas exibe a lista. Quando o organizador clica em "Fazer check-in" (método POST), a view grava a presença e redireciona para a mesma tela. Esse redirecionamento evita que o registro seja repetido caso a página seja atualizada. O método `get_or_create` complementa essa proteção: se a presença já existir, nada é duplicado.

## 2. Organização dos arquivos

| Arquivo | Responsabilidade |
|---|---|
| `web/models.py` | Tabelas próprias da interface |
| `web/forms.py` | Formulários e suas validações |
| `web/views.py` | Lógica de cada tela |
| `web/urls.py` | Endereços das telas |
| `web/ferramentas.py` | Funções de apoio: QR Code, agenda, conflitos, orçamento e prontidão |
| `web/assistente.py` | Respostas do assistente do evento |
| `web/templates/web/` | Páginas HTML |
| `web/templates/web/base.html` | Estrutura comum a todas as páginas e todo o CSS |

Todos os arquivos possuem comentários que explicam a finalidade de cada trecho.

## 3. Tabelas da interface

Mantive as tabelas da interface em `web/models.py`, separadas dos modelos do back-end (`eventos`). Dessa forma, a interface pode receber novos recursos sem alterar a estrutura da API.

| Tabela | O que armazena |
|---|---|
| `CodigoAcesso` | Código de 6 caracteres de cada evento |
| `VagasEvento` | Limite de vagas, em que 0 significa sem limite |
| `DonoEvento` | Usuário que criou o evento |
| `MembroEquipe` | Pessoas da equipe organizadora |
| `Tarefa` | Itens do checklist, com grupo, responsável e prazo |
| `PrevisaoOrcamento` e `Lancamento` | Valor previsto e gastos realizados por categoria |
| `Fornecedor` | Fornecedores, valores, vencimentos e situação de pagamento |
| `CheckIn` | Presença dos participantes no evento |

Todas se relacionam com o `Evento` por chave estrangeira. Assim, ao excluir um evento, os dados associados a ele são removidos juntos.

## 4. Telas de entrada

As telas de entrada seguem um mesmo layout: um painel à esquerda, com o nome do sistema e uma breve apresentação, e o formulário à direita. Esse layout está em um único template (`entrada_base.html`), reaproveitado pelas demais telas por herança.

A tela inicial separa os dois perfis de usuário em duas abas, **Organizador** e **Participante**:

| Endereço | Finalidade |
|---|---|
| `/` | Login do organizador, por usuário e senha ou pela conta Google |
| `/participante/` | Escolha entre "Já tenho um código" e "Quero me inscrever" |
| `/entrar/` | Acesso ao evento por meio do código |
| `/inscricao/` | Inscrição do participante |

O login do organizador utiliza o `LoginView`, componente do próprio Django, que valida usuário e senha e controla a sessão. O participante não possui conta: o código do evento é a sua forma de acesso.

## 5. Painel do organizador

O painel só pode ser acessado após o login. Cada organizador visualiza apenas os eventos que criou, e essa verificação é feita por uma função auxiliar, `_meu_evento`, usada por todas as telas do painel:

```python
def _meu_evento(request, evento_id):
    return get_object_or_404(_eventos_do_usuario(request), pk=evento_id)
```

Se o evento pertencer a outro usuário, o sistema responde com "página não encontrada", e não revela sequer a existência do evento. O administrador do sistema enxerga todos.

O menu lateral organiza as telas em grupos:

| Menu | Endereço | O que o organizador faz |
|---|---|---|
| Meus eventos | `/organizador/` | Consulta seus eventos, com status, código e inscritos |
| Visão geral | `/organizador/evento/<id>/` | Acompanha métricas, prontidão e alertas |
| Programação | `.../programacao/` | Cadastra e edita atividades, organizadas por dia |
| Checklist | `.../checklist/` | Controla as tarefas, agrupadas por assunto |
| Orçamento | `.../orcamento/` | Compara o valor previsto com o gasto |
| Check-in | `.../checkin/` | Registra a presença no dia do evento |
| Participantes | `.../participantes/` | Consulta inscritos e o código de acesso |
| Equipe | `.../equipe/` | Gerencia os membros da organização |
| Fornecedores | `.../fornecedores/` | Acompanha valores e vencimentos |

Todas as telas do painel herdam de `painel_base.html`, que contém o menu e o botão de sair. Para destacar a página atual no menu, o template compara o nome da rota em uso com o de cada item:

```html
<a class="ni {% if nome_url == 'checklist' %}on{% endif %}" href="{% url 'checklist' evento.id %}">
```

## 6. Telas do participante

| Endereço | Finalidade |
|---|---|
| `/e/<codigo>/` | Página do evento, com a programação separada por dia |
| `/e/<codigo>/ingresso/` | Ingresso com QR Code, liberado mediante o e-mail da inscrição |
| `/e/<codigo>/agenda.ics` | Download da agenda do evento |
| `/e/<codigo>/assistente/` | Conversa com o assistente do evento |

Um botão flutuante, fixo no canto inferior direito da tela, dá acesso rápido ao assistente. Ele é um link comum estilizado com CSS, sem JavaScript.

## 7. Estilo visual

Todo o CSS está concentrado em `base.html`, dividido em seções comentadas. As cores e as fontes ficam em variáveis no início do arquivo:

```css
:root {
    --painel: #0F1932;   /* azul-noite do menu e dos blocos escuros */
    --ouro: #E0AF49;     /* dourado de destaque */
    --esmeralda: #1F5E4B;
    --areia: #F2EEE5;
}
```

Com isso, a identidade visual pode ser alterada em um único ponto. As regras foram escritas primeiro para o celular, e os ajustes para telas largas ficam em um bloco `@media (min-width: 800px)`, sempre posicionado ao final do arquivo, para que sobrescrevam as regras anteriores. Em telas pequenas, o menu lateral passa para o topo e as colunas se empilham.

Elementos gráficos, como o anel de porcentagem da prontidão e as barras de progresso, são feitos apenas com CSS. O anel usa um `conic-gradient`, e a porcentagem é enviada pelo template em uma variável CSS:

```html
<div class="anel" style="--pct: {{ prontidao }}"><span>{{ prontidao }}%</span></div>
```
