# 4. Funcionalidades e lógica

[← Voltar ao início](../README.md)

Neste documento explico as principais funcionalidades, como as implementei e a lógica por trás de cada uma. O código das regras está em `web/ferramentas.py` e `web/views.py`.

## 1. Código de acesso

**Objetivo:** permitir que o participante entre no evento sem criar conta.

**Como fiz:** ao criar um evento, o sistema gera um código de 6 caracteres sorteado entre letras e números. Retirei `O`, `0`, `I` e `1` do alfabeto para evitar confusão na digitação.

```python
ALFABETO = 'ABCDEFGHJKLMNPQRSTUVWXYZ23456789'

def gerar_codigo():
    return ''.join(secrets.choice(ALFABETO) for _ in range(6))
```

**Lógica:**
- Uso o módulo `secrets` (e não `random`) porque o sorteio é seguro e imprevisível.
- O método `save()` do modelo `CodigoAcesso` gera um código novo e, enquanto ele já existir no banco, sorteia outro. Assim, dois eventos nunca têm o mesmo código.
- A relação entre evento e código é de 1 para 1.

## 2. Inscrição e vagas

**Objetivo:** o participante se inscreve sozinho, e o organizador controla o limite de vagas.

**Como fiz:** a view `inscrever` valida o formulário, procura o evento pelo código e cadastra a pessoa.

```python
participante, _ = Participante.objects.get_or_create(
    email=dados['email'],
    defaults={'nome': dados['nome'], 'celular': dados['celular'], 'tipo': dados['tipo']},
)
ja_inscrito = evento.participantes.filter(pk=participante.pk).exists()
if not ja_inscrito and esta_lotado(evento):
    erro = 'As vagas deste evento acabaram.'
else:
    evento.participantes.add(participante)
```

**Lógica:**
- `get_or_create` busca a pessoa pelo e-mail, que é único. Se ela já existe, é reaproveitada; se não, é criada. Isso evita cadastros duplicados.
- Antes de inscrever, a função `esta_lotado` compara o número de inscritos com o limite de vagas. O valor 0 significa "sem limite".
- Quem já estava inscrito não é bloqueado nem duplicado: recebe apenas a confirmação.
- O limite fica na tabela `VagasEvento`, separada do modelo do back-end.

## 3. Programação e conflitos de horário

**Objetivo:** avisar o organizador quando a mesma pessoa foi escalada para duas atividades ao mesmo tempo.

```python
def achar_conflitos(atividades):
    por_responsavel = {}
    for a in atividades:
        if a.responsavel_id:
            por_responsavel.setdefault(a.responsavel_id, []).append(a)
    conflitos = []
    for lista in por_responsavel.values():
        for i, x in enumerate(lista):
            for y in lista[i + 1:]:
                if x.horario_inicio < y.horario_fim and y.horario_inicio < x.horario_fim:
                    conflitos.append((x, y))
    return conflitos
```

**Lógica:**
1. Agrupo as atividades por responsável, em um dicionário.
2. Dentro de cada grupo, comparo as atividades duas a duas.
3. Duas atividades se sobrepõem quando **cada uma começa antes de a outra terminar**. Essa condição cobre todos os casos de sobreposição, inclusive quando uma está inteira dentro da outra.
4. As atividades em conflito são destacadas em vermelho na programação e entram nos alertas da visão geral.

A programação é exibida por dia. A view reúne os dias do evento e os dias que têm atividade, e a aba escolhida chega pelo endereço (`?dia=2`).

## 4. Prontidão do evento

**Objetivo:** mostrar, em uma porcentagem, o quanto o evento está pronto.

```python
itens = [
    {'texto': 'Programação completa, com responsáveis e sem conflitos', 'ok': programacao_ok},
    {'texto': 'Checklist concluído', 'ok': checklist_ok},
    {'texto': 'Orçamento dentro do previsto', 'ok': orcamento_ok},
    {'texto': 'Participantes inscritos', 'ok': inscritos > 0},
]
prontidao = sum(25 for item in itens if item['ok'])
```

**Lógica:** são quatro critérios, cada um vale 25%. O resultado (0, 25, 50, 75 ou 100) alimenta o anel da visão geral. Cada critério tem uma condição objetiva: por exemplo, o checklist só conta quando existe ao menos uma tarefa e todas estão concluídas. Isso impede que um evento vazio apareça como pronto.

## 5. Alertas de atenção

A função `calcular_painel` monta uma lista de avisos, cada um com um nível (`alerta` em vermelho ou `aviso` em amarelo). Ela verifica conflitos, atividades sem responsável, tarefas atrasadas ou que vencem em 7 dias, categorias do orçamento acima do previsto, pagamentos de fornecedores em atraso ou próximos do vencimento e evento lotado. Se não houver nada, a tela exibe "Tudo em ordem por enquanto".

## 6. Orçamento

**Objetivo:** comparar o que foi previsto com o que foi gasto, por categoria.

```python
previsto = {p.categoria: p.valor for p in PrevisaoOrcamento.objects.filter(evento=evento)}
gasto = {l['categoria']: l['total'] for l in evento.lancamentos.values('categoria').annotate(total=Sum('valor'))}
```

**Lógica:**
- As categorias são fixas: Estrutura, Alimentação, Divulgação, Brindes e Outros.
- O previsto vem da tabela `PrevisaoOrcamento`, com um valor por categoria.
- O gasto é a soma (`Sum`) dos lançamentos de cada categoria, calculada pelo banco de dados.
- Para cada categoria, calculo a porcentagem gasta (limitada a 100, para a barra não ultrapassar a caixa) e marco `estourou` quando o gasto supera o previsto. Nesse caso a barra fica vermelha.
- Ao marcar um fornecedor como pago, a view cria também um lançamento na categoria dele, e os dois registros ficam coerentes.

## 7. Check-in

**Objetivo:** registrar a presença no dia do evento.

```python
CheckIn.objects.get_or_create(evento=evento, participante=participante)
```

**Lógica:**
- A tabela `CheckIn` tem uma restrição de unicidade (evento + participante), então a mesma pessoa não pode ter dois registros.
- O `get_or_create` complementa a restrição no código: se a presença já existe, nada é duplicado.
- A busca por nome usa `nome__icontains`, que ignora maiúsculas e minúsculas.
- A ação "Desfazer" apaga o registro.

## 8. Ingresso, QR Code e agenda

**Ingresso:** o participante informa o e-mail da inscrição. A view procura esse e-mail entre os inscritos do evento e, se encontrar, gera o QR Code com o texto `GE:<código>:<id do participante>`.

```python
def gerar_qr(texto):
    qr = segno.make(texto, error='m')
    return qr.svg_data_uri(scale=5, border=1, dark='#101B33', light='#F4EEDF')
```

A biblioteca `segno` devolve o QR Code como uma imagem SVG incorporada diretamente na página, sem arquivos adicionais. O nível de correção de erro `m` mantém a leitura mesmo com pequenas falhas na imagem.

**Agenda:** `gerar_ics` monta um arquivo no formato iCalendar (`.ics`), aceito pelos aplicativos de calendário.
- O arquivo tem um evento para o período inteiro e um evento para cada atividade.
- Os horários são convertidos para UTC, como o formato exige.
- Vírgulas, pontos e vírgulas e quebras de linha dos textos recebem "escape" (uma barra antes), para não quebrar o arquivo.
- A view devolve o conteúdo com o cabeçalho `Content-Disposition`, que faz o navegador baixar o arquivo.

## 9. Assistente do evento

**Objetivo:** responder perguntas comuns do participante sobre o evento.

O assistente funciona por regras, sem inteligência artificial. A função `responder` segue estas etapas:

1. **Normaliza a pergunta:** converte para minúsculas, remove acentos e separa em palavras.
2. **Procura uma atividade citada:** compara as palavras da pergunta com as do título de cada atividade. Se encontra, responde sobre ela (horário, local ou responsável, conforme a pergunta).
3. **Procura palavras-chave** na ordem: cumprimento, programação, local, datas, responsáveis, inscritos e ingresso.
4. **Resposta padrão:** se nada se aplica, informa o que o assistente sabe responder.

```python
def _tem(palavras, comecos):
    return any(p.startswith(c) for p in palavras for c in comecos)
```

A comparação é pelo **início** da palavra: o trecho `termin` reconhece "termina", "terminar" e "término". O histórico da conversa fica na sessão do navegador e guarda as últimas 12 mensagens.

## 10. Separação entre organizadores

Cada evento tem um dono (`DonoEvento`). Todas as telas do painel buscam o evento por uma função que filtra pelo usuário logado:

```python
def _meu_evento(request, evento_id):
    return get_object_or_404(_eventos_do_usuario(request), pk=evento_id)
```

Se o evento é de outra pessoa, o sistema responde "página não encontrada". A lista de pessoas já cadastradas também é limitada aos participantes dos eventos do próprio organizador, para não expor dados de terceiros. O administrador do sistema vê todos os eventos.
