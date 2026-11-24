# Alterações da interface — Gestão de Eventos

Legenda: **NOVO** = arquivo/recurso criado agora · **ALTERADO** = já existia e mudou · **MANTIDO** = só ganhou comentário.
Nenhum model da dupla (`eventos/models.py`) foi alterado. Tudo novo fica no app `web`.

## Banco de dados (app `web`)
| Arquivo | Situação | O que mudou |
|---|---|---|
| `web/models.py` | ALTERADO | Novas tabelas: `VagasEvento` (limite de vagas, 0 = sem limite), `MembroEquipe`, `Tarefa`, `PrevisaoOrcamento`, `Lancamento`, `Fornecedor`, `CheckIn`. `CodigoAcesso` não mudou. |
| `web/admin.py` | ALTERADO | Registra as novas tabelas no admin. |
| `web/migrations/` | A GERAR | Rodar `makemigrations web` e `migrate` (comandos abaixo). |

## Lógica (Python)
| Arquivo | Situação | O que mudou |
|---|---|---|
| `web/forms.py` | ALTERADO | `EventoForm` ganhou o campo Vagas e a regra "fim não pode ser antes do início". NOVOS: `InscricaoForm`, `TarefaForm`, `LancamentoForm`, `PrevisaoForm`, `MembroForm`, `FornecedorForm`. |
| `web/ferramentas.py` | ALTERADO | Removidos os gráficos antigos. NOVOS: `achar_conflitos`, `total_vagas`, `esta_lotado`, `resumo_orcamento`, novo `calcular_painel` (métricas, prontidão 4×25%, "Precisa de atenção", próximas tarefas). QR e agenda (.ics) mantidos. |
| `web/views.py` | ALTERADO | NOVAS telas: participante, inscrição, programação por dia, editar/excluir atividade, checklist, orçamento, check-in, equipe, fornecedores, remover participante. ALTERADAS: Meus eventos, novo/editar evento (vagas), visão geral, participantes. |
| `web/urls.py` | ALTERADO | Novas rotas (`/participante/`, `/inscricao/`, checklist, orçamento, check-in, equipe, fornecedores etc.), todas do organizador protegidas por login. |

## Telas (HTML + CSS dentro do `base.html`)
| Arquivo | Situação |
|---|---|
| `base.html` | ALTERADO (CSS organizado em seções comentadas; sem imagens nem JavaScript) |
| `entrada_base.html`, `_abas.html` | NOVO (metade azul-noite + abas Organizador/Participante) |
| `home.html`, `entrar.html` | ALTERADO (login do organizador e entrar com código) |
| `participante.html`, `inscricao.html`, `inscricao_ok.html` | NOVO |
| `painel_base.html` | ALTERADO (menu com todos os itens ativos; "em breve" removido) |
| `painel_form.html` | NOVO (formulário genérico do painel) |
| `organizador_painel.html`, `evento_dashboard.html`, `evento_form.html`, `evento_programacao.html`, `evento_participantes.html`, `evento_publico.html`, `atividade_form.html` | ALTERADO |
| `evento_checklist.html`, `evento_orcamento.html`, `evento_checkin.html`, `evento_equipe.html`, `evento_fornecedores.html` | NOVO |
| `ingresso.html`, `assistente.html`, `evento_excluir.html`, `participante_form.html` | MANTIDO (só comentário) |

## Decisões que tomei (diga se quiser mudar)
- Vagas ficam em tabela própria (`VagasEvento`), para não mexer no model da dupla.
- Categorias do orçamento são fixas: Estrutura, Alimentação, Divulgação, Brindes e Outros.
- Marcar um fornecedor como pago também registra o gasto no orçamento.

## Como testar (PowerShell, na pasta do projeto)
```
.\.venv\Scripts\python.exe manage.py makemigrations web --settings=config.settings_local
.\.venv\Scripts\python.exe manage.py migrate --settings=config.settings_local
.\.venv\Scripts\python.exe manage.py runserver --settings=config.settings_local
```
