# 4. Funcionalidades e regras

[← Voltar ao início](../README.md)

Explico aqui as regras de negócio. O código está em `web/ferramentas.py` e `web/views.py`.

## Código de acesso

Cada evento recebe automaticamente um código de 6 caracteres. O alfabeto exclui `O`, `0`, `I` e `1` para evitar confusão ao digitar. O participante usa esse código para entrar no evento e para se inscrever.

## Inscrição e vagas

1. O participante informa código, nome, e-mail, celular e tipo.
2. Se o e-mail já existe no sistema, a pessoa cadastrada é reaproveitada; senão, é criada.
3. Se o limite de vagas foi atingido, a inscrição é recusada.
4. Quem já estava inscrito recebe a confirmação sem duplicidade.

## Programação e conflitos

A programação é exibida por dia. Considero **conflito** quando a mesma pessoa é responsável por duas atividades cujos horários se sobrepõem, isto é, uma começa antes de a outra terminar. Essas atividades aparecem destacadas em vermelho.

## Prontidão do evento

Uma porcentagem de 0 a 100 calculada com quatro critérios de 25% cada:

1. Programação completa: há atividades, todas com responsável e sem conflitos.
2. Checklist concluído: há tarefas e todas foram feitas.
3. Orçamento dentro do previsto: há previsão e o gasto não a ultrapassa.
4. Há participantes inscritos.

## Precisa de atenção

A visão geral lista avisos automáticos: conflitos de horário, atividades sem responsável, tarefas atrasadas ou que vencem em 7 dias, categorias do orçamento acima do previsto, pagamentos de fornecedores atrasados ou próximos do vencimento e evento lotado.

## Orçamento

As categorias são fixas: Estrutura, Alimentação, Divulgação, Brindes e Outros. O organizador define o valor previsto de cada uma e registra os gastos. A barra da categoria fica vermelha quando o gasto passa do previsto. Ao marcar um fornecedor como pago, o sistema registra o gasto no orçamento automaticamente.

## Check-in

O organizador busca o participante pelo nome e confirma a presença. O sistema impede o check-in duplicado e permite desfazer.

## Ingresso, QR Code e agenda

- O ingresso mostra os dados do participante e um QR Code gerado com a biblioteca `segno`. O conteúdo do QR é `GE:<código>:<id do participante>`.
- A agenda é um arquivo `.ics`, aceito pelos principais aplicativos de calendário.

## Assistente do evento

O assistente funciona por regras, sem inteligência artificial. Ele normaliza a pergunta (minúsculas, sem acentos), procura palavras-chave e responde sobre local, datas, programação, responsáveis, ingresso, inscritos e atividades específicas. Quando não entende, indica o que sabe responder. O histórico da conversa fica na sessão do navegador.

## Privacidade entre organizadores

Cada evento guarda quem o criou (`DonoEvento`). Um organizador acessa apenas os próprios eventos e só vê, na lista de pessoas já cadastradas, quem participa dos seus eventos. O administrador do sistema vê tudo.
