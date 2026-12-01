# =====================================================================
# views.py — a "lógica" de cada tela: recebe o pedido do navegador,
# busca/grava no banco e devolve o HTML (template).
# Legenda: NOVO = criado agora | ALTERADO = já existia e mudou.
# =====================================================================
from datetime import date, timedelta
from decimal import Decimal

from django.contrib.auth import login
from django.shortcuts import render, get_object_or_404, redirect
from django.http import HttpResponse
from django.db.models import Sum
from django.utils import timezone
from django.views.decorators.http import require_POST

from eventos.models import Evento, Participante  # só LEMOS os models da colega, não alteramos
from .assistente import responder
from .forms import (CadastroForm, EventoForm, AtividadeForm, ParticipanteForm, InscricaoForm,
                    TarefaForm, LancamentoForm, PrevisaoForm, MembroForm, FornecedorForm)
from .models import (DonoEvento, CodigoAcesso, VagasEvento, MembroEquipe, Tarefa,
                     PrevisaoOrcamento, Lancamento, Fornecedor, CheckIn, CATEGORIAS)
from .ferramentas import (gerar_qr, gerar_ics, calcular_painel, achar_conflitos,
                          resumo_orcamento, esta_lotado, total_vagas)


# ---------------------------------------------------------------------
# Funções auxiliares (NOVO) — usadas por várias telas
# ---------------------------------------------------------------------

def _status(evento):
    # NOVO: devolve (texto do status, dias que faltam) a partir das datas do evento
    hoje = date.today()
    if hoje < evento.data_inicio:
        return 'Em breve', (evento.data_inicio - hoje).days
    if hoje <= evento.data_fim:
        return 'Acontecendo agora', 0
    return 'Encerrado', 0


def _eventos_do_usuario(request):
    # NOVO: eventos que este usuário pode gerenciar (o administrador do sistema vê todos)
    if request.user.is_superuser:
        return Evento.objects.all()
    return Evento.objects.filter(dono__usuario=request.user)


def _meu_evento(request, evento_id):
    # NOVO: busca o evento, mas só se for do usuário logado; senão mostra "não encontrado" (404)
    return get_object_or_404(_eventos_do_usuario(request), pk=evento_id)


def _cadastrados_do_usuario(request, evento):
    # NOVO: pessoas já cadastradas nos eventos do usuário e que ainda não estão neste evento (privacidade entre organizadores)
    if request.user.is_superuser:
        base = Participante.objects.all()
    else:
        base = Participante.objects.filter(eventos_inscritos__in=_eventos_do_usuario(request)).distinct()
    return base.exclude(eventos_inscritos=evento)


def _formulario_painel(request, evento, form, titulo, destino, botao='Salvar'):
    # NOVO: mostra um formulário simples dentro do painel (template genérico painel_form.html)
    contexto = {'evento': evento, 'form': form, 'titulo': titulo,
                'voltar': destino, 'botao': botao}
    return render(request, 'web/painel_form.html', contexto)


def _salvar_vagas(evento, vagas):
    # NOVO: grava o limite de vagas na tabela própria (0 = sem limite)
    VagasEvento.objects.update_or_create(evento=evento, defaults={'vagas': vagas or 0})


# ---------------------------------------------------------------------
# ENTRADA: organizador e participante
# ---------------------------------------------------------------------

def home(request):
    # (mantida) o login do organizador é feito pelo LoginView em urls.py
    return render(request, 'web/home.html')


def criar_conta(request):
    # NOVO: o organizador cria a própria conta e já entra no painel, sem precisar fazer login de novo
    if request.user.is_authenticated:
        return redirect('painel_organizador')
    form = CadastroForm(request.POST or None)  # sem POST, mostra o formulário vazio
    if request.method == 'POST' and form.is_valid():
        usuario = form.save()  # grava o usuário com a senha já criptografada
        login(request, usuario, backend='django.contrib.auth.backends.ModelBackend')  # entra direto
        return redirect('painel_organizador')
    return render(request, 'web/criar_conta.html', {'form': form})


def area_participante(request):
    # NOVO: tela com as duas opções do participante (já tenho código / quero me inscrever)
    return render(request, 'web/participante.html')


def entrar_codigo(request):
    # (mantida) o participante digita o código do evento
    erro = None
    if request.method == 'POST':
        codigo = request.POST.get('codigo', '').strip().upper()  # tira espaços e deixa em maiúsculas
        acesso = CodigoAcesso.objects.filter(codigo=codigo).first()  # procura o código no banco
        if acesso:
            return redirect('evento_publico', codigo=acesso.codigo)
        erro = 'Código não encontrado. Confira e tente de novo.'
    return render(request, 'web/entrar.html', {'erro': erro})


def inscrever(request, codigo=None):
    # NOVO: o participante se inscreve sozinho no evento, usando o código
    erro = None
    if request.method == 'POST':
        form = InscricaoForm(request.POST)
        if form.is_valid():
            dados = form.cleaned_data
            acesso = CodigoAcesso.objects.select_related('evento').filter(codigo=dados['codigo']).first()
            if acesso is None:
                form.add_error('codigo', 'Código não encontrado. Confira e tente de novo.')
            else:
                evento = acesso.evento
                # get_or_create: se o e-mail já existe, reaproveita a pessoa; senão cria
                participante, _ = Participante.objects.get_or_create(
                    email=dados['email'],
                    defaults={'nome': dados['nome'], 'celular': dados['celular'], 'tipo': dados['tipo']},
                )
                ja_inscrito = evento.participantes.filter(pk=participante.pk).exists()
                if not ja_inscrito and esta_lotado(evento):
                    erro = 'As vagas deste evento acabaram.'
                else:
                    if not ja_inscrito:
                        evento.participantes.add(participante)  # liga pessoa e evento (N:N)
                    contexto = {'evento': evento, 'codigo': acesso.codigo,
                                'participante': participante, 'ja_inscrito': ja_inscrito}
                    return render(request, 'web/inscricao_ok.html', contexto)
    else:
        inicial = {'codigo': codigo or ''}  # já vem preenchido se veio do link do evento
        if request.user.is_authenticated:  # NOVO: quem entrou com o Google já vem com nome e e-mail
            inicial['nome'] = request.user.get_full_name() or request.user.first_name
            inicial['email'] = request.user.email
        form = InscricaoForm(initial=inicial)
    return render(request, 'web/inscricao.html', {'form': form, 'erro': erro})


# ---------------------------------------------------------------------
# ORGANIZADOR: eventos
# ---------------------------------------------------------------------

def painel_organizador(request):
    # ALTERADO: agora cada card mostra status, código e vagas
    eventos = _eventos_do_usuario(request).select_related('codigo_acesso').order_by('data_inicio')  # ALTERADO: só os eventos do usuário
    lista = []
    for e in eventos:
        status, dias = _status(e)
        lista.append({'evento': e, 'status': status, 'dias': dias,
                      'codigo': getattr(e, 'codigo_acesso', None),
                      'inscritos': e.participantes.count(), 'vagas': total_vagas(e)})
    return render(request, 'web/organizador_painel.html', {'lista': lista})


def novo_evento(request):
    if request.method == 'POST':
        form = EventoForm(request.POST)
        if form.is_valid():
            evento = form.save()  # grava o evento no banco
            CodigoAcesso.objects.create(evento=evento)  # gera o código de acesso sozinho
            DonoEvento.objects.create(evento=evento, usuario=request.user)  # NOVO: marca quem criou
            _salvar_vagas(evento, form.cleaned_data.get('vagas'))  # ALTERADO: grava as vagas
            return redirect('dashboard_evento', evento_id=evento.id)
    else:
        form = EventoForm()
    return render(request, 'web/evento_form.html', {'form': form})


def editar_evento(request, evento_id):
    evento = _meu_evento(request, evento_id)
    if request.method == 'POST':
        form = EventoForm(request.POST, instance=evento)  # instance: atualiza, não cria outro
        if form.is_valid():
            form.save()
            _salvar_vagas(evento, form.cleaned_data.get('vagas'))  # ALTERADO
            return redirect('dashboard_evento', evento_id=evento.id)
    else:
        # ALTERADO: o campo vagas não é do model da colega, então preenchemos à mão
        form = EventoForm(instance=evento, initial={'vagas': total_vagas(evento)})
    return render(request, 'web/evento_form.html', {'form': form, 'evento': evento, 'editando': True})


def excluir_evento(request, evento_id):
    evento = _meu_evento(request, evento_id)
    if request.method == 'POST':
        evento.delete()  # só apaga quando o organizador confirma (POST)
        return redirect('painel_organizador')
    return render(request, 'web/evento_excluir.html', {'evento': evento})


def dashboard_evento(request, evento_id):
    # ALTERADO: usa o novo calcular_painel (métricas, prontidão, atenção, próximas tarefas)
    evento = _meu_evento(request, evento_id)
    status, dias = _status(evento)
    contexto = {'evento': evento, 'status': status, 'dias': dias,
                'total_atividades': evento.atividades.count()}
    contexto.update(calcular_painel(evento))
    return render(request, 'web/evento_dashboard.html', contexto)


# ---------------------------------------------------------------------
# ORGANIZADOR: programação
# ---------------------------------------------------------------------

def programacao(request, evento_id):
    # ALTERADO: abas por dia (?dia=N) e destaque de conflitos
    evento = _meu_evento(request, evento_id)
    todas = list(evento.atividades.select_related('responsavel').order_by('horario_inicio'))
    # dias = todos os dias do evento + qualquer dia que tenha atividade
    dias = set()
    d = evento.data_inicio
    while d <= evento.data_fim and len(dias) < 60:  # limite de segurança
        dias.add(d)
        d += timedelta(days=1)
    for a in todas:
        dias.add(timezone.localtime(a.horario_inicio).date())
    dias = sorted(dias)
    try:
        escolhido = int(request.GET.get('dia', 1))
    except ValueError:
        escolhido = 1
    escolhido = min(max(escolhido, 1), len(dias))  # mantém entre 1 e o último dia
    dia_atual = dias[escolhido - 1]
    do_dia = [a for a in todas if timezone.localtime(a.horario_inicio).date() == dia_atual]
    # ids de atividades em conflito (mesma pessoa em dois horários sobrepostos)
    ids_conflito = set()
    for x, y in achar_conflitos(todas):
        ids_conflito.update([x.id, y.id])
    abas = [{'numero': i + 1, 'data': dia} for i, dia in enumerate(dias)]
    contexto = {'evento': evento, 'atividades': do_dia, 'abas': abas, 'dia_numero': escolhido,
                'dia_atual': dia_atual, 'ids_conflito': ids_conflito}
    return render(request, 'web/evento_programacao.html', contexto)


def nova_atividade(request, evento_id):
    evento = _meu_evento(request, evento_id)
    if request.method == 'POST':
        form = AtividadeForm(request.POST)
        if form.is_valid():
            atividade = form.save(commit=False)  # monta, mas ainda não grava
            atividade.evento = evento  # liga ao evento da página (1:N)
            atividade.save()
            return redirect('programacao', evento_id=evento.id)
    else:
        form = AtividadeForm()
    return render(request, 'web/atividade_form.html', {'form': form, 'evento': evento})


def editar_atividade(request, evento_id, atividade_id):
    # NOVO: edita uma atividade existente
    evento = _meu_evento(request, evento_id)
    atividade = get_object_or_404(evento.atividades, pk=atividade_id)
    if request.method == 'POST':
        form = AtividadeForm(request.POST, instance=atividade)
        if form.is_valid():
            form.save()
            return redirect('programacao', evento_id=evento.id)
    else:
        form = AtividadeForm(instance=atividade)
    return render(request, 'web/atividade_form.html', {'form': form, 'evento': evento, 'editando': True})


@require_POST
def excluir_atividade(request, evento_id, atividade_id):
    # NOVO: apaga a atividade (só por POST, para ninguém apagar clicando num link por engano)
    evento = _meu_evento(request, evento_id)
    get_object_or_404(evento.atividades, pk=atividade_id).delete()
    return redirect('programacao', evento_id=evento.id)


# ---------------------------------------------------------------------
# ORGANIZADOR: checklist (NOVO)
# ---------------------------------------------------------------------

def checklist(request, evento_id):
    evento = _meu_evento(request, evento_id)
    tarefas = list(evento.tarefas.select_related('responsavel'))
    total = len(tarefas)
    feitas = sum(1 for t in tarefas if t.concluida)
    grupos = []
    for chave, nome in Tarefa.GRUPOS:  # agrupa as tarefas por grupo, na ordem definida no model
        itens = [t for t in tarefas if t.grupo == chave]
        if itens:
            grupos.append({'nome': nome, 'itens': itens})
    contexto = {'evento': evento, 'grupos': grupos, 'total': total, 'feitas': feitas,
                'pct': round(feitas * 100 / total) if total else 0, 'hoje': date.today()}
    return render(request, 'web/evento_checklist.html', contexto)


def nova_tarefa(request, evento_id):
    evento = _meu_evento(request, evento_id)
    if request.method == 'POST':
        form = TarefaForm(request.POST, evento=evento)
        if form.is_valid():
            tarefa = form.save(commit=False)
            tarefa.evento = evento
            tarefa.save()
            return redirect('checklist', evento_id=evento.id)
    else:
        form = TarefaForm(evento=evento)
    return _formulario_painel(request, evento, form, 'Nova tarefa', 'checklist', 'Adicionar tarefa')


@require_POST
def alternar_tarefa(request, evento_id, tarefa_id):
    # NOVO: marca/desmarca a tarefa como concluída
    evento = _meu_evento(request, evento_id)
    tarefa = get_object_or_404(evento.tarefas, pk=tarefa_id)
    tarefa.concluida = not tarefa.concluida
    tarefa.save()
    return redirect('checklist', evento_id=evento.id)


@require_POST
def excluir_tarefa(request, evento_id, tarefa_id):
    evento = _meu_evento(request, evento_id)
    get_object_or_404(evento.tarefas, pk=tarefa_id).delete()
    return redirect('checklist', evento_id=evento.id)


# ---------------------------------------------------------------------
# ORGANIZADOR: orçamento (NOVO)
# ---------------------------------------------------------------------

def orcamento(request, evento_id):
    evento = _meu_evento(request, evento_id)
    contexto = {'evento': evento, 'lancamentos': evento.lancamentos.all()[:30]}
    contexto.update(resumo_orcamento(evento))
    return render(request, 'web/evento_orcamento.html', contexto)


def novo_lancamento(request, evento_id):
    evento = _meu_evento(request, evento_id)
    if request.method == 'POST':
        form = LancamentoForm(request.POST)
        if form.is_valid():
            lanc = form.save(commit=False)
            lanc.evento = evento
            lanc.save()
            return redirect('orcamento', evento_id=evento.id)
    else:
        form = LancamentoForm()
    return _formulario_painel(request, evento, form, 'Novo gasto', 'orcamento', 'Registrar gasto')


def editar_previsto(request, evento_id):
    # NOVO: define quanto se pretende gastar em cada categoria
    evento = _meu_evento(request, evento_id)
    atuais = {p.categoria: p.valor for p in evento.previsoes.all()}
    if request.method == 'POST':
        form = PrevisaoForm(request.POST, previsoes=atuais)
        if form.is_valid():
            for chave, _nome in CATEGORIAS:
                valor = form.cleaned_data.get(chave) or Decimal('0')
                PrevisaoOrcamento.objects.update_or_create(
                    evento=evento, categoria=chave, defaults={'valor': valor})
            return redirect('orcamento', evento_id=evento.id)
    else:
        form = PrevisaoForm(previsoes=atuais)
    return _formulario_painel(request, evento, form, 'Valor previsto por categoria', 'orcamento', 'Salvar previsão')


@require_POST
def excluir_lancamento(request, evento_id, lancamento_id):
    evento = _meu_evento(request, evento_id)
    get_object_or_404(evento.lancamentos, pk=lancamento_id).delete()
    return redirect('orcamento', evento_id=evento.id)


# ---------------------------------------------------------------------
# ORGANIZADOR: check-in (NOVO)
# ---------------------------------------------------------------------

def checkin(request, evento_id):
    evento = _meu_evento(request, evento_id)
    if request.method == 'POST':
        participante = get_object_or_404(evento.participantes, pk=request.POST.get('participante'))
        if request.POST.get('acao') == 'desfazer':
            CheckIn.objects.filter(evento=evento, participante=participante).delete()
        else:
            CheckIn.objects.get_or_create(evento=evento, participante=participante)  # não duplica
        return redirect('checkin', evento_id=evento.id)
    busca = request.GET.get('q', '').strip()
    inscritos = evento.participantes.order_by('nome')
    if busca:
        inscritos = inscritos.filter(nome__icontains=busca)  # busca pelo nome
    presentes = set(evento.checkins.values_list('participante_id', flat=True))
    lista = [{'p': p, 'presente': p.id in presentes} for p in inscritos]
    contexto = {'evento': evento, 'lista': lista, 'busca': busca,
                'total': evento.participantes.count(), 'qtd_presentes': len(presentes)}
    return render(request, 'web/evento_checkin.html', contexto)


# ---------------------------------------------------------------------
# ORGANIZADOR: participantes
# ---------------------------------------------------------------------

def participantes(request, evento_id):
    # ALTERADO: mostra código de acesso e situação do check-in de cada inscrito
    evento = _meu_evento(request, evento_id)
    if request.method == 'POST':
        participante = get_object_or_404(_cadastrados_do_usuario(request, evento), pk=request.POST.get('participante'))
        if esta_lotado(evento):
            pass  # sem vagas: não inscreve (a tela já avisa)
        else:
            evento.participantes.add(participante)
        return redirect('participantes', evento_id=evento.id)
    presentes = set(evento.checkins.values_list('participante_id', flat=True))
    inscritos = [{'p': p, 'presente': p.id in presentes} for p in evento.participantes.order_by('nome')]
    disponiveis = _cadastrados_do_usuario(request, evento).order_by('nome')  # ALTERADO: só gente dos eventos do próprio organizador
    contexto = {'evento': evento, 'inscritos': inscritos, 'disponiveis': disponiveis,
                'codigo': getattr(evento, 'codigo_acesso', None), 'lotado': esta_lotado(evento)}
    return render(request, 'web/evento_participantes.html', contexto)


def novo_participante(request, evento_id):
    evento = _meu_evento(request, evento_id)
    if request.method == 'POST':
        form = ParticipanteForm(request.POST)
        if form.is_valid():
            participante = form.save()
            evento.participantes.add(participante)
            return redirect('participantes', evento_id=evento.id)
    else:
        form = ParticipanteForm()
    return render(request, 'web/participante_form.html', {'form': form, 'evento': evento})


@require_POST
def remover_participante(request, evento_id, participante_id):
    # NOVO: tira a pessoa do evento (não apaga o cadastro dela)
    evento = _meu_evento(request, evento_id)
    evento.participantes.remove(participante_id)
    CheckIn.objects.filter(evento=evento, participante_id=participante_id).delete()
    return redirect('participantes', evento_id=evento.id)


# ---------------------------------------------------------------------
# ORGANIZADOR: equipe (NOVO)
# ---------------------------------------------------------------------

def equipe(request, evento_id):
    evento = _meu_evento(request, evento_id)
    membros = [{'m': m, 'qtd': m.tarefas.count(),
                'iniciais': ''.join(p[0] for p in m.nome.split()[:2]).upper()}
               for m in evento.equipe.all()]
    return render(request, 'web/evento_equipe.html', {'evento': evento, 'membros': membros})


def novo_membro(request, evento_id):
    evento = _meu_evento(request, evento_id)
    if request.method == 'POST':
        form = MembroForm(request.POST)
        if form.is_valid():
            membro = form.save(commit=False)
            membro.evento = evento
            membro.save()
            return redirect('equipe', evento_id=evento.id)
    else:
        form = MembroForm()
    return _formulario_painel(request, evento, form, 'Novo membro da equipe', 'equipe', 'Adicionar membro')


@require_POST
def excluir_membro(request, evento_id, membro_id):
    evento = _meu_evento(request, evento_id)
    get_object_or_404(evento.equipe, pk=membro_id).delete()
    return redirect('equipe', evento_id=evento.id)


# ---------------------------------------------------------------------
# ORGANIZADOR: fornecedores (NOVO)
# ---------------------------------------------------------------------

def fornecedores(request, evento_id):
    evento = _meu_evento(request, evento_id)
    lista = evento.fornecedores.all()
    total = lista.aggregate(t=Sum('valor'))['t'] or Decimal('0')
    pago = lista.filter(pago=True).aggregate(t=Sum('valor'))['t'] or Decimal('0')
    contexto = {'evento': evento, 'lista': lista, 'total': total, 'pago': pago,
                'a_pagar': total - pago, 'hoje': date.today()}
    return render(request, 'web/evento_fornecedores.html', contexto)


def novo_fornecedor(request, evento_id):
    evento = _meu_evento(request, evento_id)
    if request.method == 'POST':
        form = FornecedorForm(request.POST)
        if form.is_valid():
            f = form.save(commit=False)
            f.evento = evento
            f.save()
            return redirect('fornecedores', evento_id=evento.id)
    else:
        form = FornecedorForm()
    return _formulario_painel(request, evento, form, 'Novo fornecedor', 'fornecedores', 'Adicionar fornecedor')


@require_POST
def pagar_fornecedor(request, evento_id, fornecedor_id):
    # NOVO: marca como pago E já lança o gasto no orçamento (assim os dois ficam coerentes)
    evento = _meu_evento(request, evento_id)
    f = get_object_or_404(evento.fornecedores, pk=fornecedor_id)
    if not f.pago:
        f.pago = True
        f.save()
        Lancamento.objects.create(evento=evento, categoria=f.categoria,
                                  descricao=f'Pagamento: {f.nome}', valor=f.valor)
    return redirect('fornecedores', evento_id=evento.id)


@require_POST
def excluir_fornecedor(request, evento_id, fornecedor_id):
    evento = _meu_evento(request, evento_id)
    get_object_or_404(evento.fornecedores, pk=fornecedor_id).delete()
    return redirect('fornecedores', evento_id=evento.id)


# ---------------------------------------------------------------------
# PARTICIPANTE: evento, ingresso, agenda, assistente
# ---------------------------------------------------------------------

def evento_publico(request, codigo):
    # ALTERADO: página do evento vista pelo participante; a programação vem agrupada por dia
    acesso = get_object_or_404(CodigoAcesso.objects.select_related('evento'), codigo=codigo)
    evento = acesso.evento
    atividades = evento.atividades.select_related('responsavel').order_by('horario_inicio')
    grupos = []  # cada grupo = um dia com as atividades dele
    for a in atividades:
        dia = timezone.localtime(a.horario_inicio).date()
        if not grupos or grupos[-1]['data'] != dia:
            grupos.append({'data': dia, 'itens': []})
        grupos[-1]['itens'].append(a)
    status, dias = _status(evento)
    contexto = {'evento': evento, 'grupos': grupos, 'codigo': codigo, 'status': status, 'dias': dias}
    return render(request, 'web/evento_publico.html', contexto)


def ingresso(request, codigo):
    # (mantida) ingresso: o participante informa o e-mail com que foi inscrito
    acesso = get_object_or_404(CodigoAcesso.objects.select_related('evento'), codigo=codigo)
    evento = acesso.evento
    participante = None
    qr = None
    erro = None
    if request.method == 'POST':
        email = request.POST.get('email', '').strip()
        participante = evento.participantes.filter(email__iexact=email).first()
        if participante:
            qr = gerar_qr(f'GE:{codigo}:{participante.id}')  # o QR guarda o evento e o participante
        else:
            erro = 'Este e-mail não está inscrito neste evento. Fale com o organizador.'
    dias = max((evento.data_inicio - date.today()).days, 0)
    contexto = {'evento': evento, 'codigo': codigo, 'participante': participante, 'qr': qr, 'erro': erro, 'dias': dias}
    return render(request, 'web/ingresso.html', contexto)


def agenda_ics(request, codigo):
    # (mantida) baixa o arquivo de agenda do evento
    acesso = get_object_or_404(CodigoAcesso.objects.select_related('evento'), codigo=codigo)
    evento = acesso.evento
    atividades = evento.atividades.order_by('horario_inicio')
    resposta = HttpResponse(gerar_ics(evento, atividades), content_type='text/calendar; charset=utf-8')
    resposta['Content-Disposition'] = f'attachment; filename="evento-{codigo}.ics"'
    return resposta


def assistente(request, codigo):
    # (mantida) conversa com o assistente; o histórico fica na sessão do navegador
    acesso = get_object_or_404(CodigoAcesso.objects.select_related('evento'), codigo=codigo)
    evento = acesso.evento
    chave = f'chat_{codigo}'
    historico = request.session.get(chave, [])
    if request.method == 'POST':
        pergunta = request.POST.get('pergunta', '').strip()
        if pergunta:
            historico.append({'autor': 'eu', 'texto': pergunta})
            historico.append({'autor': 'assistente', 'texto': responder(evento, pergunta)})
            request.session[chave] = historico[-12:]
        return redirect('assistente', codigo=codigo)
    return render(request, 'web/assistente.html', {'evento': evento, 'codigo': codigo, 'historico': historico})
