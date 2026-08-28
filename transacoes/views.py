import io
import json
from datetime import date

from django.contrib import messages
from django.db.models import Sum
from django.http import HttpResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone

from .forms import TransacaoForm
from .models import Transacao

MESES_PT = {
    1: 'Janeiro', 2: 'Fevereiro', 3: 'Março', 4: 'Abril',
    5: 'Maio', 6: 'Junho', 7: 'Julho', 8: 'Agosto',
    9: 'Setembro', 10: 'Outubro', 11: 'Novembro', 12: 'Dezembro',
}


def _calcular_totais(queryset):
    """Retorna (total_entradas, total_saidas, saldo) para um queryset de Transacao."""
    entradas = queryset.filter(tipo=Transacao.ENTRADA).aggregate(total=Sum('valor'))['total'] or 0
    saidas = queryset.filter(tipo=Transacao.SAIDA).aggregate(total=Sum('valor'))['total'] or 0
    saldo = entradas - saidas
    return entradas, saidas, saldo


def dashboard(request):
    """Painel principal: cards de totais + últimas movimentações com busca e filtros."""
    todas_transacoes = Transacao.objects.all()
    total_entradas, total_saidas, saldo = _calcular_totais(todas_transacoes)

    # ── Busca por descrição ou valor ──────────────────────────────────────────
    busca = request.GET.get('busca', '').strip()
    # ── Filtro por tipo ───────────────────────────────────────────────────────
    filtro_tipo = request.GET.get('tipo', 'todas')
    # ── Ordenação ─────────────────────────────────────────────────────────────
    ordenacao = request.GET.get('ordem', 'recentes')

    transacoes_filtradas = todas_transacoes

    if busca:
        from django.db.models import Q, Value
        from django.db.models.functions import Cast
        from django.db.models import CharField
        # DecimalField não suporta icontains diretamente; convertemos para texto
        transacoes_filtradas = transacoes_filtradas.annotate(
            valor_str=Cast('valor', output_field=CharField())
        ).filter(
            Q(descricao__icontains=busca) | Q(valor_str__icontains=busca)
        )

    if filtro_tipo == 'entradas':
        transacoes_filtradas = transacoes_filtradas.filter(tipo=Transacao.ENTRADA)
    elif filtro_tipo == 'saidas':
        transacoes_filtradas = transacoes_filtradas.filter(tipo=Transacao.SAIDA)

    if ordenacao == 'maior_valor':
        transacoes_filtradas = transacoes_filtradas.order_by('-valor')
    elif ordenacao == 'menor_valor':
        transacoes_filtradas = transacoes_filtradas.order_by('valor')
    else:  # recentes (padrão)
        transacoes_filtradas = transacoes_filtradas.order_by('-data', '-criado_em')

    context = {
        'total_entradas': total_entradas,
        'total_saidas': total_saidas,
        'saldo': saldo,
        'transacoes': transacoes_filtradas,
        'total_registros': todas_transacoes.count(),
        # Filtros ativos (para repopular os controles)
        'busca': busca,
        'filtro_tipo': filtro_tipo,
        'ordenacao': ordenacao,
    }
    return render(request, 'transacoes/dashboard.html', context)


def transacao_criar(request):
    """Cadastra uma nova movimentação (entrada ou saída)."""
    if request.method == 'POST':
        form = TransacaoForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Transação cadastrada com sucesso!')
            return redirect('dashboard')
    else:
        form = TransacaoForm(initial={'data': date.today()})

    return render(request, 'transacoes/transacao_form.html', {
        'form': form,
        'titulo': 'Nova Transação',
    })


def transacao_editar(request, pk):
    """Edita uma movimentação já existente."""
    transacao = get_object_or_404(Transacao, pk=pk)

    if request.method == 'POST':
        form = TransacaoForm(request.POST, instance=transacao)
        if form.is_valid():
            form.save()
            messages.success(request, 'Transação atualizada com sucesso!')
            return redirect('dashboard')
    else:
        form = TransacaoForm(instance=transacao)

    return render(request, 'transacoes/transacao_form.html', {
        'form': form,
        'titulo': 'Editar Transação',
    })


def transacao_excluir(request, pk):
    """Confirma e exclui uma movimentação."""
    transacao = get_object_or_404(Transacao, pk=pk)

    if request.method == 'POST':
        transacao.delete()
        messages.success(request, 'Transação excluída com sucesso!')
        return redirect('dashboard')

    return render(request, 'transacoes/transacao_confirm_delete.html', {
        'transacao': transacao,
    })


def relatorio_mensal(request):
    """Relatório filtrado por mês/ano com resumo e lista do período."""
    hoje = timezone.localdate()

    try:
        mes = int(request.GET.get('mes', hoje.month))
        ano = int(request.GET.get('ano', hoje.year))
    except (TypeError, ValueError):
        mes, ano = hoje.month, hoje.year

    transacoes_periodo = Transacao.objects.filter(data__month=mes, data__year=ano)
    total_entradas, total_saidas, saldo = _calcular_totais(transacoes_periodo)

    anos_disponiveis = sorted(
        set(Transacao.objects.values_list('data__year', flat=True)) | {hoje.year},
        reverse=True,
    )

    context = {
        'transacoes': transacoes_periodo,
        'total_entradas': total_entradas,
        'total_saidas': total_saidas,
        'saldo': saldo,
        'mes': mes,
        'ano': ano,
        'mes_nome': MESES_PT.get(mes, ''),
        'meses': MESES_PT,
        'anos_disponiveis': anos_disponiveis,
    }
    return render(request, 'transacoes/relatorio_mensal.html', context)


def historico_anual(request):
    """Histórico anual: gráfico de barras com entradas/saídas por mês."""
    hoje = timezone.localdate()

    try:
        ano = int(request.GET.get('ano', hoje.year))
    except (TypeError, ValueError):
        ano = hoje.year

    # Mês selecionado para o detalhe abaixo do gráfico (opcional)
    try:
        mes_detalhe = int(request.GET.get('mes_detalhe', 0))
        if mes_detalhe not in range(1, 13):
            mes_detalhe = 0
    except (TypeError, ValueError):
        mes_detalhe = 0

    anos_disponiveis = sorted(
        set(Transacao.objects.values_list('data__year', flat=True)) | {hoje.year},
        reverse=True,
    )

    # ── Dados mensais para o gráfico ─────────────────────────────────────────
    dados_meses = []
    for mes in range(1, 13):
        qs = Transacao.objects.filter(data__year=ano, data__month=mes)
        entradas = float(qs.filter(tipo=Transacao.ENTRADA).aggregate(total=Sum('valor'))['total'] or 0)
        saidas = float(qs.filter(tipo=Transacao.SAIDA).aggregate(total=Sum('valor'))['total'] or 0)
        dados_meses.append({'mes': mes, 'nome': MESES_PT[mes], 'entradas': entradas, 'saidas': saidas})

    # ── Totais anuais ─────────────────────────────────────────────────────────
    qs_ano = Transacao.objects.filter(data__year=ano)
    total_entradas_ano, total_saidas_ano, saldo_ano = _calcular_totais(qs_ano)

    # ── Detalhe do mês selecionado ────────────────────────────────────────────
    transacoes_mes = None
    detalhe_entradas = detalhe_saidas = detalhe_saldo = 0
    mes_detalhe_nome = ''
    if mes_detalhe:
        transacoes_mes = Transacao.objects.filter(data__year=ano, data__month=mes_detalhe)
        detalhe_entradas, detalhe_saidas, detalhe_saldo = _calcular_totais(transacoes_mes)
        mes_detalhe_nome = MESES_PT.get(mes_detalhe, '')

    # ── Serializa dados do gráfico como JSON para o template ─────────────────
    chart_labels = json.dumps(list(MESES_PT.values()), ensure_ascii=False)
    chart_entradas = json.dumps([d['entradas'] for d in dados_meses])
    chart_saidas = json.dumps([d['saidas'] for d in dados_meses])

    context = {
        'ano': ano,
        'anos_disponiveis': anos_disponiveis,
        'dados_meses': dados_meses,
        'chart_labels': chart_labels,
        'chart_entradas': chart_entradas,
        'chart_saidas': chart_saidas,
        'total_entradas_ano': total_entradas_ano,
        'total_saidas_ano': total_saidas_ano,
        'saldo_ano': saldo_ano,
        'mes_detalhe': mes_detalhe,
        'mes_detalhe_nome': mes_detalhe_nome,
        'transacoes_mes': transacoes_mes,
        'detalhe_entradas': detalhe_entradas,
        'detalhe_saidas': detalhe_saidas,
        'detalhe_saldo': detalhe_saldo,
        'meses': MESES_PT,
    }
    return render(request, 'transacoes/historico_anual.html', context)


def relatorio_mensal_pdf(request):
    """Gera e retorna um PDF do relatório mensal com base no filtro mes/ano."""
    from reportlab.lib import colors
    from reportlab.lib.pagesizes import A4
    from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
    from reportlab.lib.units import cm
    from reportlab.platypus import (
        SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, HRFlowable,
    )

    hoje = timezone.localdate()

    try:
        mes = int(request.GET.get('mes', hoje.month))
        ano = int(request.GET.get('ano', hoje.year))
    except (TypeError, ValueError):
        mes, ano = hoje.month, hoje.year

    transacoes_periodo = Transacao.objects.filter(
        data__month=mes, data__year=ano
    ).order_by('-data', '-criado_em')
    total_entradas, total_saidas, saldo = _calcular_totais(transacoes_periodo)
    mes_nome = MESES_PT.get(mes, '')

    # ── Configuração do documento ─────────────────────────────────────────────
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        rightMargin=2 * cm,
        leftMargin=2 * cm,
        topMargin=2 * cm,
        bottomMargin=2 * cm,
    )

    styles = getSampleStyleSheet()
    cor_verde = colors.HexColor('#198754')
    cor_vermelho = colors.HexColor('#dc3545')
    cor_cinza = colors.HexColor('#6c757d')
    cor_header = colors.HexColor('#212529')
    cor_linha_par = colors.HexColor('#f8f9fa')

    style_titulo = ParagraphStyle(
        'Titulo',
        parent=styles['Title'],
        fontSize=18,
        textColor=cor_header,
        spaceAfter=4,
    )
    style_subtitulo = ParagraphStyle(
        'Subtitulo',
        parent=styles['Normal'],
        fontSize=11,
        textColor=cor_cinza,
        spaceAfter=12,
    )
    style_label = ParagraphStyle(
        'Label',
        parent=styles['Normal'],
        fontSize=9,
        textColor=cor_cinza,
    )
    style_valor = ParagraphStyle(
        'Valor',
        parent=styles['Normal'],
        fontSize=14,
        fontName='Helvetica-Bold',
    )

    elementos = []

    # ── Cabeçalho ─────────────────────────────────────────────────────────────
    elementos.append(Paragraph('Meu Financeiro', style_titulo))
    elementos.append(Paragraph(f'Relatório Mensal — {mes_nome} de {ano}', style_subtitulo))
    elementos.append(HRFlowable(width='100%', thickness=1, color=cor_cinza, spaceAfter=16))

    # ── Resumo de totais ──────────────────────────────────────────────────────
    cor_saldo = cor_verde if saldo >= 0 else cor_vermelho

    def celula_resumo(label, valor, cor):
        return [
            Paragraph(label, style_label),
            Paragraph(f'R$ {valor:,.2f}'.replace(',', 'X').replace('.', ',').replace('X', '.'), 
                      ParagraphStyle('V', parent=style_valor, textColor=cor)),
        ]

    resumo_data = [
        [celula_resumo('Entradas', total_entradas, cor_verde),
         celula_resumo('Gastos', total_saidas, cor_vermelho),
         celula_resumo('Saldo do Mês', saldo, cor_saldo)],
    ]

    # Achata para Table (cada célula deve ser uma lista de Flowables)
    resumo_flat = [[
        [Paragraph('Entradas', style_label),
         Paragraph(f'R$ {total_entradas:,.2f}'.replace(',', 'X').replace('.', ',').replace('X', '.'),
                   ParagraphStyle('VE', parent=style_valor, textColor=cor_verde))],
        [Paragraph('Gastos', style_label),
         Paragraph(f'R$ {total_saidas:,.2f}'.replace(',', 'X').replace('.', ',').replace('X', '.'),
                   ParagraphStyle('VS', parent=style_valor, textColor=cor_vermelho))],
        [Paragraph('Saldo do Mês', style_label),
         Paragraph(f'R$ {saldo:,.2f}'.replace(',', 'X').replace('.', ',').replace('X', '.'),
                   ParagraphStyle('VB', parent=style_valor, textColor=cor_saldo))],
    ]]

    largura_util = A4[0] - 4 * cm
    col_resumo = largura_util / 3

    t_resumo = Table(resumo_flat, colWidths=[col_resumo] * 3)
    t_resumo.setStyle(TableStyle([
        ('BOX', (0, 0), (-1, -1), 0.5, colors.HexColor('#dee2e6')),
        ('INNERGRID', (0, 0), (-1, -1), 0.5, colors.HexColor('#dee2e6')),
        ('BACKGROUND', (0, 0), (-1, -1), colors.white),
        ('TOPPADDING', (0, 0), (-1, -1), 10),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 10),
        ('LEFTPADDING', (0, 0), (-1, -1), 12),
        ('RIGHTPADDING', (0, 0), (-1, -1), 12),
        ('ROUNDEDCORNERS', [4]),
    ]))
    elementos.append(t_resumo)
    elementos.append(Spacer(1, 0.6 * cm))

    # ── Tabela de transações ──────────────────────────────────────────────────
    style_th = ParagraphStyle('TH', parent=styles['Normal'], fontSize=9,
                               fontName='Helvetica-Bold', textColor=colors.white)
    style_td = ParagraphStyle('TD', parent=styles['Normal'], fontSize=9, textColor=cor_header)
    style_td_entrada = ParagraphStyle('TDE', parent=style_td, textColor=cor_verde)
    style_td_saida = ParagraphStyle('TDS', parent=style_td, textColor=cor_vermelho)

    cabecalho = [
        Paragraph('Descrição', style_th),
        Paragraph('Data', style_th),
        Paragraph('Tipo', style_th),
        Paragraph('Valor', style_th),
    ]

    linhas = [cabecalho]
    for t in transacoes_periodo:
        is_entrada = t.is_entrada
        sinal = '+' if is_entrada else '-'
        cor_valor = cor_verde if is_entrada else cor_vermelho
        tipo_label = 'Entrada' if is_entrada else 'Saída'
        valor_fmt = f'{sinal} R$ {t.valor:,.2f}'.replace(',', 'X').replace('.', ',').replace('X', '.')
        linhas.append([
            Paragraph(t.descricao, style_td),
            Paragraph(t.data.strftime('%d/%m/%Y'), style_td),
            Paragraph(tipo_label, style_td_entrada if is_entrada else style_td_saida),
            Paragraph(valor_fmt, ParagraphStyle('TV', parent=style_td, textColor=cor_valor, alignment=2)),
        ])

    col_desc = largura_util * 0.40
    col_data = largura_util * 0.18
    col_tipo = largura_util * 0.17
    col_val = largura_util * 0.25

    t_trans = Table(linhas, colWidths=[col_desc, col_data, col_tipo, col_val], repeatRows=1)

    estilos_tabela = [
        ('BACKGROUND', (0, 0), (-1, 0), cor_header),
        ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, cor_linha_par]),
        ('BOX', (0, 0), (-1, -1), 0.5, colors.HexColor('#dee2e6')),
        ('INNERGRID', (0, 0), (-1, -1), 0.3, colors.HexColor('#dee2e6')),
        ('TOPPADDING', (0, 0), (-1, -1), 7),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 7),
        ('LEFTPADDING', (0, 0), (-1, -1), 8),
        ('RIGHTPADDING', (0, 0), (-1, -1), 8),
        ('ALIGN', (3, 0), (3, -1), 'RIGHT'),
    ]
    if len(linhas) == 1:
        # Sem transações: adiciona linha de aviso
        linhas.append([
            Paragraph(f'Nenhuma transação em {mes_nome} de {ano}.', style_td),
            '', '', '',
        ])
        estilos_tabela.append(('SPAN', (0, 1), (-1, 1)))

    t_trans.setStyle(TableStyle(estilos_tabela))
    elementos.append(t_trans)

    # ── Rodapé informativo ────────────────────────────────────────────────────
    elementos.append(Spacer(1, 0.4 * cm))
    elementos.append(HRFlowable(width='100%', thickness=0.5, color=cor_cinza))
    elementos.append(Spacer(1, 0.2 * cm))
    elementos.append(Paragraph(
        f'Gerado em {hoje.strftime("%d/%m/%Y")} — Meu Financeiro',
        ParagraphStyle('Rodape', parent=styles['Normal'], fontSize=8, textColor=cor_cinza, alignment=1),
    ))

    doc.build(elementos)

    buffer.seek(0)
    nome_arquivo = f'relatorio_{mes_nome.lower()}_{ano}.pdf'
    response = HttpResponse(buffer, content_type='application/pdf')
    response['Content-Disposition'] = f'attachment; filename="{nome_arquivo}"'
    return response
