"""Static printable decision report, with no network calls or active content."""
from decimal import Decimal
from html import escape
from .project import ProjectReport
from .portfolio import PortfolioRisk
from .succession import SuccessionReport


def _money(value):
    if value is None:
        return "Não informado"
    return "R$ " + format(value, ",.2f").translate(str.maketrans(",.", ".,"))


def _number(value):
    return "Não aplicável" if value is None else format(value, ".4f").replace(".", ",")


def _percent(value):
    return format(value * 100, ".2f").replace(".", ",") + "%"


def _table(headers, rows):
    th = "".join('<th scope="col">' + escape(str(v)) + "</th>" for v in headers)
    tr = "".join("<tr>" + "".join("<td>" + escape(str(v)) + "</td>" for v in row) + "</tr>" for row in rows)
    return "<table><thead><tr>" + th + "</tr></thead><tbody>" + tr + "</tbody></table>"


def _distribution(d):
    return " / ".join(_number(x) for x in (d.low, d.mode, d.high))


def project_report_html(report: ProjectReport, *, portfolio=None, succession=None) -> str:
    """Render a recalculated project report plus optional, separately scoped scenarios.

    Use analyze_project first. The optional risk and succession models are
    not automatically reconciled with the cash budgets; no financial
    recommendation, approval, valuation, or legal opinion is inferred.
    The document is standalone UTF-8 HTML; open locally and print if desired.
    """
    if not isinstance(report, ProjectReport):
        raise ValueError("Expected ProjectReport.")
    if portfolio is not None and not isinstance(portfolio, PortfolioRisk):
        raise ValueError("Expected PortfolioRisk.")
    if succession is not None and not isinstance(succession, SuccessionReport):
        raise ValueError("Expected SuccessionReport.")
    parts = ['<!doctype html><html lang="pt-BR"><head><meta charset="utf-8">',
             '<meta name="viewport" content="width=device-width,initial-scale=1">',
             '<meta http-equiv="Content-Security-Policy" content="default-src \'none\'; style-src \'unsafe-inline\'">',
             '<title>AgroFinBR | Relatório agrofinanceiro</title>',
             '<style>body{font:15px/1.5 system-ui,sans-serif;color:#172d27;margin:24px auto;padding:0 16px;max-width:1050px}h1,h2,h3{line-height:1.2}h2{border-bottom:2px solid #396653;padding-bottom:6px;margin-top:32px}table{width:100%;border-collapse:collapse;margin:12px 0 20px}th,td{padding:8px;border:1px solid #c6d3cb;text-align:left;overflow-wrap:anywhere}th{background:#e9f0eb}p{max-width:80ch}.table-wrap{overflow-x:auto}@media print{body{margin:0;max-width:none;font-size:10pt}thead{display:table-header-group}tr{break-inside:avoid}h2,h3{break-after:avoid}.table-wrap{overflow:visible}}</style></head><body>',
             '<header><h1>Relatório agrofinanceiro</h1><p>AgroFinBR · relatório local de cenários · formato 1</p></header>',
             '<p>Valores nominais declarados pelo usuário. Modelo experimental, não auditado por profissional externo; não é parecer bancário, contábil ou jurídico. Os módulos opcionais não alteram o orçamento de caixa.</p>']
    for period in report.periods:
        parts.append("<section><h2>Período: " + escape(period.start) + "</h2>")
        base, stress = period.base, period.stress
        metrics = [
            ("Caixa inicial", "opening_cash"), ("Reserva mínima", "minimum_reserve"),
            ("Recebimentos", "receipts"), ("Despesas operacionais", "operating_costs"),
            ("Tributos e retiradas", "taxes_withdrawals"), ("Investimentos", "capital_spending"),
            ("Serviço da dívida", "debt_service"), ("Novos financiamentos", "financing_inflows"),
            ("Caixa antes da dívida", "cash_before_debt"), ("Caixa final", "closing_cash"),
            ("Menor saldo (inclui mês zero)", "minimum_cash"),
            ("Maior insuficiência frente à reserva", "maximum_reserve_shortfall"),
            ("Caixa inicial necessário", "required_opening_cash")]
        rows = [(label, _money(getattr(base, field)), _money(getattr(stress, field))) for label, field in metrics]
        rows.extend([("Cobertura de dívida simplificada", _number(base.coverage_ratio), _number(stress.coverage_ratio)),
                     ("Mês de menor saldo", base.minimum_cash_month, stress.minimum_cash_month)])
        parts.append(_table(("Indicador", "Base", "Estresse"), rows))
        parts.append("<p>Pagamentos conhecidos após o horizonte: " + escape(_money(period.known_future_debt_service)) +
                     ". Componentes com pagamentos futuros desconhecidos: " +
                     escape(", ".join(period.unknown_future_debt_components) or "nenhum declarado") +
                     ". Não representam saldo devedor.</p>")
        parts.append("<h3>Componentes do orçamento</h3>")
        parts.append(_table(("Código", "Escopo", "Recebimentos", "Despesas operacionais", "Dívida no período", "Dívida após o período"),
                            ((c.code, c.scope, _money(sum((m.receipts for m in c.months), Decimal(0))),
                              _money(sum((m.operating_costs for m in c.months), Decimal(0))),
                              _money(sum((m.debt_service for m in c.months), Decimal(0))),
                              _money(c.future_debt_service)) for c in period.components)))
        parts.append("<h3>Saldos mensais</h3>")
        parts.append(_table(("Mês", "Caixa base", "Caixa estresse", "Insuficiência base", "Insuficiência estresse"),
                            ((a.month, _money(a.closing_cash), _money(b.closing_cash),
                              _money(a.reserve_shortfall), _money(b.reserve_shortfall))
                             for a, b in zip(base.rows, stress.rows))))
        parts.append("</section>")
    if report.references:
        parts.append("<section><h2>Referências públicas declaradas</h2>")
        parts.append(_table(("Produto", "Safra", "UF", "kg/ha", "Levantamento", "Publicação", "Fonte"),
                            ((r.product, r.season, r.uf, _number(r.yield_kg_ha), r.survey,
                              r.publication_date, r.source) for r in report.references)))
        parts.append("</section>")
    if portfolio is not None:
        p = portfolio
        parts.append("<section><h2>Risco conjunto das atividades</h2><p>Hipóteses simuladas, não probabilidades calibradas. Não equivalem a saldo de caixa. " +
                     escape(f"Amostras: {p.samples}; semente: {p.seed}; gerador: {p.generator}.") + "</p>")
        s = p.summary
        parts.append(_table(("Indicador", "Resultado"), (
            ("Resultado médio", _money(s.mean)), ("Percentil 5", _money(s.p05)),
            ("Mediana", _money(s.median)), ("Percentil 95", _money(s.p95)),
            ("Média dos piores 5%", _money(s.lower_5pct_mean)), ("Frequência de prejuízo", _percent(s.fraction_negative)),
            ("Resultado-alvo", _money(p.target_result)), ("Frequência abaixo do alvo", _percent(p.fraction_below_target)),
            ("Alguma atividade com resultado negativo", _percent(p.fraction_any_activity_negative)),
            ("Custo compartilhado (mín./moda/máx.)", _distribution(p.shared_cost)))))
        parts.append(_table(("Atividade", "Quantidade", "Preço", "Custo variável unitário", "Custo fixo", "Acoplamento preço/quantidade", "Peso de choque comum", "Resultado médio"),
                            ((r.activity.code, _distribution(r.activity.assumptions.quantity),
                              _distribution(r.activity.assumptions.price), _distribution(r.activity.assumptions.variable_cost),
                              _distribution(r.activity.assumptions.fixed_cost),
                              _number(r.activity.assumptions.price_quantity_coupling),
                              _percent(r.activity.common_shock_weight), _money(r.summary.mean)) for r in p.activities)))
        parts.append("</section>")
    if succession is not None:
        s = succession
        parts.append("<section><h2>Continuidade patrimonial</h2><p>Divisão econômica hipotética, não determinação de direitos hereditários, impostos ou viabilidade jurídica. Nenhuma venda ou financiamento é presumido.</p>")
        parts.append(_table(("Indicador", "Valor"), (
            ("Ativos líquidos", _money(s.liquid_assets)), ("Ativos não líquidos", _money(s.nonliquid_assets)),
            ("Passivos totais", _money(s.liabilities)), ("Dívida a pagar agora", _money(s.debt_due_now)),
            ("Custos de transferência informados", _money(s.transfer_costs)),
            ("Patrimônio líquido após custos", _money(s.net_equity_after_costs)),
            ("Déficit patrimonial", _money(s.patrimonial_deficit)), ("Pagamentos em dinheiro", _money(s.cash_settlements)),
            ("Equivalente não monetário", _money(s.in_kind_equivalent)),
            ("Caixa após usos imediatos", _money(s.cash_after_immediate_uses)),
            ("Reserva mínima", _money(s.minimum_reserve)), ("Insuficiência de caixa frente à reserva", _money(s.reserve_shortfall)))))
        parts.append(_table(("Código", "Participação (pb)", "Parcela em dinheiro (pb)", "Valor econômico", "Dinheiro", "Não monetário"),
                            ((r.share.code, r.share.share_bps, r.share.cash_bps,
                              _money(r.economic_allocation), _money(r.cash_settlement), _money(r.in_kind_equivalent))
                             for r in s.allocations)))
        parts.append("</section>")
    parts.append("<footer><p>Revise unidades, período, premissas e completude dos dados antes de qualquer decisão. Não compartilhe relatórios com dados privados sem autorização.</p></footer></body></html>")
    return "\n".join(parts)
