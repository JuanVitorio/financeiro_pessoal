from datetime import date

from django.contrib import messages
from django.db.models import Sum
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
    """Painel principal: cards de totais + últimas movimentações."""
    todas_transacoes = Transacao.objects.all()
    total_entradas, total_saidas, saldo = _calcular_totais(todas_transacoes)

    context = {
        'total_entradas': total_entradas,
        'total_saidas': total_saidas,
        'saldo': saldo,
        'transacoes': todas_transacoes[:10],
        'total_registros': todas_transacoes.count(),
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
