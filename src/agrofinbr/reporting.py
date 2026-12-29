"""Static printable decision report, with no network calls or active content."""
from collections.abc import Sequence
from datetime import date
from decimal import Decimal, ROUND_HALF_UP, localcontext
from fractions import Fraction
from html import escape
from .cashflow import LiquidityReport
from .cost_reference import COST_PRODUCTS, CostPriceComparison, ReferenceCostScenario
from .credit import RuralCreditCropYear, RuralCreditMonth, RuralCreditWindow, RuralCreditYear, _window_dates
from .crop import CropSeasonComparison
from .decision import FeedBudget, InsuranceScenario, PriceProtection
from .diagnosis import FinancialDiagnosis
from .economics import EconomicBudget, PartialBudget
from .hedge import HedgeResult
from .integration import IntegratedCropCreditPlan
from .investment import FinancingResult, InvestmentResult
from .leasing import LandUseReport
from .livestock import DairyResult, FeedlotResult
from .machinery import MachineryComparison
from .planning import FarmPlan
from .project import ProjectReport, _period, activity_impacts
from .portfolio import PortfolioRisk
from .price_profile import PriceProfile
from .reconciliation import Reconciliation, _index
from .risk import RiskResult
from .seasonal_credit import SeasonalCredit
from .succession import SuccessionReport
from .wholefarm import WholeFarmResult


def _as_decimal(value) -> Decimal:
    if isinstance(value, Decimal):
        return value
    if isinstance(value, Fraction):
        with localcontext() as ctx:
            numerator = Decimal(value.numerator)
            # A non-tie n/d is at least 1/(200*d) from a half-cent.
            # Keep division error below that distance before display rounding.
            ctx.prec = max(40, numerator.adjusted() + 5)
            return numerator / Decimal(value.denominator)
    return Decimal(str(value))


def _money(value):
    if value is None:
        return "Não informado"
    v = _as_decimal(value)
    if v == 0:
        v = Decimal(0)
    # Match the browser’s BRL formatter for half-cent ties in either direction.
    with localcontext() as ctx:
        ctx.rounding = ROUND_HALF_UP
        digits = format(v.copy_abs(), ",.2f").translate(str.maketrans(",.", ".,"))
    return ("-R$ " if v < 0 and digits != "0,00" else "R$ ") + digits


def _number(value):
    if value is None:
        return "Não aplicável"
    v = _as_decimal(value)
    if v == 0:
        v = Decimal(0)
    out = format(v, ",.2f").translate(str.maketrans(",.", ".,"))
    return "0,00" if out == "-0,00" else out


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
             '<style>body{font:15px/1.5 system-ui,sans-serif;color:#172d27;margin:24px auto;padding:0 16px;max-width:1050px}h1,h2,h3{line-height:1.2}h2{border-bottom:2px solid #396653;padding-bottom:6px;margin-top:32px}table{width:100%;border-collapse:collapse;margin:12px 0 20px;font-variant-numeric:tabular-nums}th,td{padding:8px;border:1px solid #c6d3cb;text-align:left;overflow-wrap:anywhere}th{background:#e9f0eb}tbody tr:nth-child(even){background:#f7faf8}p{max-width:80ch}.table-wrap{overflow-x:auto}@media print{body{margin:0;max-width:none;font-size:10pt}thead{display:table-header-group}tr{break-inside:avoid}h2,h3{break-after:avoid}.table-wrap{overflow:visible}}</style></head><body>',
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
        impacts = activity_impacts(period)
        if impacts:
            parts.append("<h3>Como cada atividade afeta a reserva?</h3>"
                         "<p>Falta máxima para manter a reserva na base " +
                         _money(base.maximum_reserve_shortfall) +
                         ". Retiramos uma atividade por vez e mantivemos dívidas e demais fluxos. "
                         "Alívio positivo significa que a atividade reduz a falta. Não some os efeitos. "
                         "O saldo operacional é de caixa, antes dos demais custos.</p>")
            parts.append(_table(("Atividade", "Saldo operacional", "Falta sem a atividade",
                                 "Alívio com a atividade", "Queda máxima dos recebimentos"),
                                ((x.code, _money(x.operating_net), _money(x.reserve_gap_without),
                                  _money(x.reserve_relief),
                                  _number(x.maximum_receipts_drop_pct) + "%"
                                  if x.maximum_receipts_drop_pct is not None else
                                  ("Base abaixo da reserva" if base.maximum_reserve_shortfall
                                   else "Sem recebimentos")) for x in impacts)))
            parts.append("<p>Queda uniforme somente nos recebimentos da atividade, sem alterar "
                         "despesas ou datas. Verifica a abertura e os 12 fechamentos, com passo "
                         "de 0,01 ponto percentual e arredondamento mensal aos centavos.</p>")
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


_COVERAGE_LABELS = {
    "below_coe": "Abaixo do COE",
    "covers_coe_only": "Cobre apenas o COE",
    "covers_cot_only": "Cobre apenas o COT",
    "covers_ct": "Cobre o CT",
}


def integrated_crop_plan_html(plan: IntegratedCropCreditPlan) -> str:
    """Render a standalone printable HTML report connecting crop season, credit, and 12-month liquidity."""
    if not isinstance(plan, IntegratedCropCreditPlan):
        raise ValueError("Expected IntegratedCropCreditPlan.")

    with localcontext() as ctx:
        ctx.prec = 40
        b_season, s_season = plan.season.base, plan.season.stress
        b_liq, s_liq = plan.base_liquidity, plan.stress_liquidity

        all_closing = [r.closing_cash for r in b_liq.rows] + [r.closing_cash for r in s_liq.rows]
        all_zero = all(v == 0 for v in all_closing)
        scale = Decimal(1) if all_zero else max(abs(v) for v in all_closing)
        scale_note = f"Escala comum: {_money(-scale)} a {_money(scale)}; zero no centro."
        if all_zero:
            scale_note += " Todos os saldos são zero."

        def _bar_cell(val: Decimal, *, is_stress: bool) -> str:
            width = float(abs(val) / scale * 50)
            left = 50 - width if val < 0 else 50
            cls = "bar loss" if val < 0 else ("bar stress" if is_stress else "bar")
            return (
                '<div class="barcell">'
                f'<div class="track" aria-hidden="true"><div class="zero"></div>'
                f'<div class="{cls}" style="left:{left:.6f}%;width:{width:.6f}%"></div></div>'
                f'<span class="value">{escape(_money(val))}</span></div>'
            )

        chart_rows = [
            f'<div class="chartrow"><span>Mês {b_row.month}</span>'
            f'{_bar_cell(b_row.closing_cash, is_stress=False)}'
            f'{_bar_cell(s_row.closing_cash, is_stress=True)}</div>'
            for b_row, s_row in zip(b_liq.rows, s_liq.rows)
        ]

    def _opt_money(v):
        return "Indefinido" if v is None else _money(v)

    def _opt_num(v):
        return "Indefinido" if v is None else _number(v)

    parts = [
        '<!doctype html><html lang="pt-BR"><head><meta charset="utf-8">',
        '<meta name="viewport" content="width=device-width,initial-scale=1">',
        '<meta name="referrer" content="no-referrer">',
        '<meta http-equiv="Content-Security-Policy" content="default-src \'none\'; style-src \'unsafe-inline\'">',
        '<title>AgroFinBR | Planejamento integrado de safra, crédito e caixa</title>',
        '<style>'
        ':root{color-scheme:light;--ink:#172d27;--muted:#526862;--line:#c6d3cb;--accent:#236b45;--loss:#a33135}'
        '*{box-sizing:border-box}body{font:15px/1.5 system-ui,sans-serif;color:var(--ink);margin:24px auto;padding:0 16px;max-width:1100px}'
        'h1,h2,h3{line-height:1.2}h2{border-bottom:2px solid #396653;padding-bottom:6px;margin-top:32px}'
        'table{width:100%;border-collapse:collapse;margin:12px 0 20px;font-variant-numeric:tabular-nums}'
        'th,td{padding:8px;border:1px solid var(--line);text-align:right;overflow-wrap:anywhere}th:first-child,td:first-child{text-align:left}'
        'th{background:#e9f0eb}tbody tr:nth-child(even){background:#f7faf8}p{max-width:85ch}.note{border-left:3px solid var(--accent);padding-left:10px;color:var(--muted)}'
        '.scroll{overflow-x:auto}'
        '.chart-key{display:flex;flex-wrap:wrap;align-items:center;gap:.5rem 1.25rem;margin:.75rem 0}'
        '.chart-key-item{display:inline-flex;align-items:center;gap:.5rem;font-weight:600;font-size:.9rem}'
        '.chart-sample{display:inline-block;width:36px;height:12px;border-radius:3px;flex:none;background:var(--accent)}'
        '.chart-sample.stress-sample{background:#64778f}.chart-sample.loss-sample{background:var(--loss)}'
        '.chart-sample.zero-sample{background:linear-gradient(to right,transparent calc(50% - .5px),#82958a calc(50% - .5px),#82958a calc(50% + .5px),transparent calc(50% + .5px));height:20px}'
        '.chartrow{display:grid;grid-template-columns:72px 1fr 1fr;gap:12px;align-items:center;margin:10px 0}'
        '.chartrow>*,.barcell{min-width:0;overflow-wrap:anywhere}'
        '.track{height:18px;position:relative;background:#edf3ed;border-radius:3px}'
        '.zero{position:absolute;height:100%;left:50%;border-left:1px solid #8c9c90}'
        '.bar{position:absolute;top:2px;bottom:2px;background:var(--accent);border-radius:2px}'
        '.bar.stress{background:#64778f}.bar.loss{background:var(--loss)}'
        '.value{font-size:.82rem;display:block;text-align:right;font-variant-numeric:tabular-nums}'
        '@media(max-width:540px){.chartrow{gap:6px;grid-template-columns:56px 1fr 1fr}}'
        '@media print{body{margin:0;max-width:none;font-size:10pt}thead{display:table-header-group}tr{break-inside:avoid}h2,h3{break-after:avoid}.scroll{overflow:visible}}'
        '</style></head><body>',
        '<header><h1>Planejamento integrado de safra, crédito e liquidez</h1>'
        '<p>AgroFinBR · relatório local experimental · separação estrita entre resultado econômico e caixa</p></header>',
        '<p class="note">Lucro econômico, depreciação, trabalho próprio e custo de oportunidade (COT/CT) não são entradas ou saídas automáticas de caixa. '
        'Apenas os percentuais declarados para o horizonte de 12 meses entram no orçamento financeiro.</p>',
    ]

    parts.append('<section><h2>1. Economia da safra (Base vs. Estresse)</h2><div class="scroll">')
    parts.append(_table(
        ("Indicador econômico", "Base", "Estresse"),
        (
            ("Área cultivada (ha)", _number(b_season.area_ha), _number(s_season.area_ha)),
            ("Produção vendável (un/ha)", _number(b_season.sold_yield_per_ha), _number(s_season.sold_yield_per_ha)),
            ("Preço por unidade vendida", _money(b_season.unit_price), _money(s_season.unit_price)),
            ("Receita econômica total", _money(b_season.total_revenue), _money(s_season.total_revenue)),
            ("COE por hectare", _money(b_season.layers[0].cost_per_ha), _money(s_season.layers[0].cost_per_ha)),
            ("COE total", _money(b_season.layers[0].total_cost), _money(s_season.layers[0].total_cost)),
            ("COT total", _money(b_season.layers[1].total_cost), _money(s_season.layers[1].total_cost)),
            ("CT total", _money(b_season.layers[2].total_cost), _money(s_season.layers[2].total_cost)),
            ("Resultado econômico (sobre CT)", _money(b_season.layers[2].margin_total), _money(s_season.layers[2].margin_total)),
            ("Preço de equilíbrio CT (R$/un)", _opt_money(b_season.layers[2].cost_per_sold_unit), _opt_money(s_season.layers[2].cost_per_sold_unit)),
            ("Produtividade de equilíbrio CT (un/ha)", _opt_num(b_season.layers[2].break_even_yield), _opt_num(s_season.layers[2].break_even_yield)),
            ("Cobertura dos custos", _COVERAGE_LABELS.get(b_season.coverage, b_season.coverage), _COVERAGE_LABELS.get(s_season.coverage, s_season.coverage)),
        ),
    ))
    parts.append(
        '<p class="note">Variação do resultado econômico entre base e estresse: '
        + escape(_money(plan.season.change_in_economic_result))
        + '.</p></div></section>'
    )

    parts.append('<section><h2>2. Reconciliação econômico → caixa (12 meses)</h2><div class="scroll">')
    parts.append(_table(
        ("Componente", "Base", "Estresse"),
        (
            ("Receita alocada no horizonte (%)", _number(plan.receipt_horizon_pct) + "%", _number(plan.receipt_horizon_pct) + "%"),
            ("Recebimentos da safra no caixa", _money(plan.base_cash_receipts), _money(plan.stress_cash_receipts)),
            ("Receita diferida ou não recebida no horizonte", _money(plan.base_deferred_or_noncash_revenue), _money(plan.stress_deferred_or_noncash_revenue)),
            ("COE alocado no horizonte (%)", _number(plan.operating_horizon_pct) + "%", _number(plan.operating_horizon_pct) + "%"),
            ("Pagamentos operacionais da safra no caixa", _money(plan.base_cash_operating_payments), _money(plan.stress_cash_operating_payments)),
            ("Parcela do COE fora do horizonte", _money(plan.base_excluded_coe), _money(plan.stress_excluded_coe)),
            ("Acréscimos não caixa de COT e CT", _money(plan.base_noncash_cot_ct_additions), _money(plan.stress_noncash_cot_ct_additions)),
        ),
    ))
    parts.append('</div></section>')

    parts.append('<section><h2>3. Crédito sazonal</h2>')
    if plan.credit_component is None:
        parts.append('<p>Nenhum crédito sazonal incluído neste plano.</p>')
    else:
        cc = plan.credit_component
        parts.append('<div class="scroll">' + _table(
            ("Indicador contratual", "Valor"),
            (
                ("Desembolso incluído no fluxo de caixa", _money(cc.included_disbursement)),
                ("Serviço da dívida no horizonte (12 meses)", _money(cc.debt_service_in_horizon)),
                ("Parcelas após o mês 12", str(cc.payments_after_horizon)),
                ("Serviço da dívida após o horizonte", _money(cc.debt_service_after_horizon)),
            ),
        ) + '</div>')
        parts.append('<p class="note">Os fluxos contratuais permanecem fixos entre os cenários base e de estresse. Pagamentos posteriores ao mês 12 não são quitados pelo saldo do horizonte.</p>')
    parts.append('</section>')

    parts.append('<section><h2>4. Liquidez mensal de 12 meses</h2><div class="scroll">')
    parts.append(_table(
        ("Indicador de caixa", "Base", "Estresse"),
        (
            ("Caixa inicial", _money(b_liq.opening_cash), _money(s_liq.opening_cash)),
            ("Reserva mínima declarada", _money(b_liq.minimum_reserve), _money(s_liq.minimum_reserve)),
            ("Caixa antes da dívida", _money(b_liq.cash_before_debt), _money(s_liq.cash_before_debt)),
            ("Caixa final (mês 12)", _money(b_liq.closing_cash), _money(s_liq.closing_cash)),
            ("Menor saldo no período", _money(b_liq.minimum_cash), _money(s_liq.minimum_cash)),
            ("Mês do menor saldo (0 = inicial)", str(b_liq.minimum_cash_month), str(s_liq.minimum_cash_month)),
            ("Maior insuficiência frente à reserva", _money(b_liq.maximum_reserve_shortfall), _money(s_liq.maximum_reserve_shortfall)),
            ("Caixa inicial mínimo para manter reserva", _money(b_liq.required_opening_cash), _money(s_liq.required_opening_cash)),
            ("Cobertura simplificada da dívida", _number(b_liq.coverage_ratio), _number(s_liq.coverage_ratio)),
        ),
    ))
    parts.append('</div><h3>Saldo de caixa ao fim de cada mês</h3>')
    parts.append(
        '<div class="chart-key" id="chart-key" aria-label="Legenda dos saldos">'
        '<span class="chart-key-item"><span class="chart-sample" aria-hidden="true"></span>Base positivo</span>'
        '<span class="chart-key-item"><span class="chart-sample stress-sample" aria-hidden="true"></span>Estresse positivo</span>'
        '<span class="chart-key-item"><span class="chart-sample loss-sample" aria-hidden="true"></span>Negativo (ambos)</span>'
        '<span class="chart-key-item"><span class="chart-sample zero-sample" aria-hidden="true"></span>Zero</span>'
        '</div>'
    )
    parts.append(f'<p id="chart-scale" class="note">{escape(scale_note)}</p>')
    parts.append('<div class="chartrow"><span></span><strong>Base</strong><strong>Estresse</strong></div>')
    parts.append(
        '<div role="group" aria-label="Saldo de caixa mensal nos cenários base e estresse" aria-describedby="chart-key chart-scale">'
        + "".join(chart_rows)
        + '</div>'
    )
    parts.append('<h3>Detalhamento mensal</h3><div class="scroll">' + _table(
        ("Mês", "Recebimentos base", "Operacional base", "Serviço da dívida", "Saldo base", "Saldo estresse", "Insuficiência estresse"),
        (
            (
                str(b_row.month),
                _money(b_row.receipts),
                _money(b_row.operating_costs),
                _money(b_row.debt_service),
                _money(b_row.closing_cash),
                _money(s_row.closing_cash),
                _money(s_row.reserve_shortfall),
            )
            for b_row, s_row in zip(b_liq.rows, s_liq.rows)
        ),
    ) + '</div></section>')
    parts.append('<footer><p>Simulação determinística com fins de análise. Confira preços, produtividade, prazos contratuais e tributos antes de qualquer decisão.</p></footer></body></html>')
    return "\n".join(parts)


_CONAB_COVERAGE_LABELS = {
    "below_variavel": "Abaixo do custo variável",
    "covers_variavel_only": "Cobre apenas custo variável",
    "covers_operacional_only": "Cobre apenas custo operacional",
    "covers_total": "Cobre custo total",
}


def cost_comparison_html(
    comparisons: Sequence[CostPriceComparison],
    *,
    scenario: ReferenceCostScenario | None = None,
) -> str:
    """Render a standalone printable HTML report comparing Conab reference costs and producer prices."""
    if isinstance(comparisons, (str, bytes)) or not isinstance(comparisons, Sequence):
        raise ValueError("Expected a sequence of CostPriceComparison.")
    for item in comparisons:
        if not isinstance(item, CostPriceComparison):
            raise ValueError("Expected CostPriceComparison entries.")
    if scenario is not None and not isinstance(scenario, ReferenceCostScenario):
        raise ValueError("Expected ReferenceCostScenario.")

    def _opt_pct(v):
        return "Indefinido" if v is None else format(v, ".2f").replace(".", ",") + "%"

    parts = [
        '<!doctype html><html lang="pt-BR"><head><meta charset="utf-8">',
        '<meta name="viewport" content="width=device-width,initial-scale=1">',
        '<meta name="referrer" content="no-referrer">',
        '<meta http-equiv="Content-Security-Policy" content="default-src \'none\'; style-src \'unsafe-inline\'">',
        '<title>AgroFinBR | Comparação entre custos de referência e preços ao produtor</title>',
        '<style>'
        ':root{color-scheme:light;--ink:#172d27;--muted:#52665a;--line:#c6d3cb;--accent:#236b45;--var:#2563eb;--op:#b45309;--price:#0f766e}'
        '*{box-sizing:border-box}body{font:15px/1.5 system-ui,sans-serif;color:var(--ink);margin:24px auto;padding:0 16px;max-width:1120px}'
        'h1,h2,h3{line-height:1.2}h2{border-bottom:2px solid #396653;padding-bottom:6px;margin-top:32px}'
        'table{width:100%;border-collapse:collapse;margin:12px 0 20px;font-variant-numeric:tabular-nums}'
        'th,td{padding:8px;border:1px solid var(--line);text-align:right;overflow-wrap:anywhere}th:first-child,td:first-child{text-align:left}'
        'th{background:#e9f0eb}tbody tr:nth-child(even){background:#f7faf8}p{max-width:85ch}.note{border-left:3px solid var(--accent);padding-left:10px;color:var(--muted)}'
        '.scroll{overflow-x:auto}'
        '.chart-key{display:flex;flex-wrap:wrap;align-items:center;gap:.5rem 1.25rem;margin:.75rem 0}'
        '.chart-key-item{display:inline-flex;align-items:center;gap:.5rem;font-weight:600;font-size:.9rem}'
        '.chart-sample{display:inline-block;width:28px;height:12px;border-radius:3px;flex:none}'
        '.chart-sample.var{background:var(--var)}.chart-sample.op{background:var(--op)}'
        '.chart-sample.tot{background:var(--accent)}.chart-sample.price{background:var(--price)}'
        '.cmp-row{display:grid;grid-template-columns:220px 1fr;gap:12px;align-items:center;margin:12px 0}'
        '.cmp-row>*{min-width:0;overflow-wrap:anywhere}'
        '.bars{display:grid;gap:4px}.bar-line{display:grid;grid-template-columns:1fr 110px;gap:8px;align-items:center}'
        '.track{height:12px;background:#edf3ed;border-radius:3px;position:relative}'
        '.fill{position:absolute;left:0;top:0;bottom:0;border-radius:3px}'
        '.fill.var{background:var(--var)}.fill.op{background:var(--op)}.fill.tot{background:var(--accent)}.fill.price{background:var(--price)}'
        '.bar-val{font-size:.82rem;text-align:right;font-variant-numeric:tabular-nums}'
        '@media(max-width:640px){.cmp-row{grid-template-columns:1fr}.bar-line{grid-template-columns:1fr 96px}}'
        '@media print{body{margin:0;max-width:none;font-size:10pt}thead{display:table-header-group}tr{break-inside:avoid}h2,h3{break-after:avoid}.scroll{overflow:visible}}'
        '</style></head><body>',
        '<header><h1>Custos de referência Conab e preços nominais ao produtor</h1>'
        '<p>AgroFinBR · relatório comparativo local · valores nominais por saca de 60 kg</p></header>',
        '<p class="note">Comparação condicionada à confirmação explícita de compatibilidade comercial, safra e qualidade pelo usuário. '
        'Custo de referência Conab não é desembolso efetivo (COE/COT/CT) nem fluxo de caixa; a diferença nominal não é margem realizada.</p>',
    ]

    if not comparisons:
        parts.append(
            '<section><h2>1. Comparação com preços compatíveis</h2>'
            '<p class="note">Nenhuma cotação mensal ao produtor em R$/saca de 60 kg compatível por produto, município/UF e mês de referência foi encontrada neste conjunto. '
            'Nenhum gráfico ou tabela vazia foi gerado.</p></section>'
        )
    else:
        with localcontext() as ctx:
            ctx.prec = 40
            scale_max = max(
                max(
                    c.reference.variavel.brl_sc60kg,
                    c.reference.operacional.brl_sc60kg,
                    c.reference.total.brl_sc60kg,
                    c.price_match.price,
                )
                for c in comparisons
            )
            scale = Decimal(1) if scale_max <= 0 else scale_max
            scale_note = f"Escala comum em R$/saca de 60 kg: R$ 0,00 a {_money(scale)}."

            chart_rows: list[str] = []
            for c in comparisons:
                r = c.reference
                p = c.price_match
                label = f"{COST_PRODUCTS.get(r.source_group, r.source_group)} · {r.municipality}/{r.uf} · {r.reference_month} ({r.sheet})"
                bars_html = []
                for cls, bar_label, amt in (
                    ("var", "Variável", r.variavel.brl_sc60kg),
                    ("op", "Operacional", r.operacional.brl_sc60kg),
                    ("tot", "Total", r.total.brl_sc60kg),
                    ("price", "Preço", p.price),
                ):
                    width = float(amt / scale * 100)
                    bars_html.append(
                        '<div class="bar-line">'
                        f'<div class="track" aria-label="{escape(bar_label)}"><div class="fill {cls}" style="width:{width:.6f}%"></div></div>'
                        f'<span class="bar-val">{escape(_money(amt))}</span>'
                        '</div>'
                    )
                chart_rows.append(
                    f'<div class="cmp-row"><strong>{escape(label)}</strong>'
                    f'<div class="bars">{"".join(bars_html)}</div></div>'
                )

        parts.append('<section><h2>1. Comparação visual por referência (R$/sc60kg)</h2>')
        parts.append(
            '<div class="chart-key" id="chart-key" aria-label="Legenda dos custos e preços">'
            '<span class="chart-key-item"><span class="chart-sample var" aria-hidden="true"></span>Custo variável Conab</span>'
            '<span class="chart-key-item"><span class="chart-sample op" aria-hidden="true"></span>Custo operacional Conab</span>'
            '<span class="chart-key-item"><span class="chart-sample tot" aria-hidden="true"></span>Custo total Conab</span>'
            '<span class="chart-key-item"><span class="chart-sample price" aria-hidden="true"></span>Preço ao produtor</span>'
            '</div>'
        )
        parts.append(f'<p id="chart-scale" class="note">{escape(scale_note)}</p>')
        parts.append(
            '<div role="group" aria-label="Comparação gráfica entre custos de referência e preços ao produtor" aria-describedby="chart-key chart-scale">'
            + "".join(chart_rows)
            + '</div></section>'
        )

        table_rows = []
        for c in comparisons:
            r = c.reference
            p = c.price_match
            table_rows.append(
                (
                    COST_PRODUCTS.get(r.source_group, r.source_group),
                    f"{r.municipality}/{r.uf}",
                    f"{r.harvest} · {r.reference_month} ({r.sheet})",
                    f"{_money(r.variavel.brl_sc60kg)} ({r.variavel.cell_brl_sc60kg})",
                    f"{_money(r.operacional.brl_sc60kg)} ({r.operacional.cell_brl_sc60kg})",
                    f"{_money(r.total.brl_sc60kg)} ({r.total.cell_brl_sc60kg})",
                    f"{_money(p.price)} ({p.source} · {p.date})",
                    _money(c.spread_over_variavel),
                    _money(c.spread_over_operacional),
                    _money(c.spread_over_total),
                    _opt_pct(c.price_to_total_pct),
                    _CONAB_COVERAGE_LABELS.get(c.coverage_band, c.coverage_band),
                )
            )
        parts.append('<section><h2>2. Detalhamento tabular e proveniência</h2><div class="scroll">')
        parts.append(
            _table(
                (
                    "Produto",
                    "Município/UF",
                    "Safra · mês · aba",
                    "Variável (cél.)",
                    "Operacional (cél.)",
                    "Total (cél.)",
                    "Preço produtor (fonte · data)",
                    "Dif. s/ variável",
                    "Dif. s/ operacional",
                    "Dif. s/ total",
                    "Preço / CT",
                    "Cobertura",
                ),
                table_rows,
            )
        )
        parts.append('</div></section>')

    if scenario is not None:
        sr = scenario.reference
        parts.append('<section><h2>3. Cenário econômico condicional com referência selecionada</h2><div class="scroll">')
        parts.append(
            _table(
                ("Indicador do cenário", "Valor"),
                (
                    ("Referência selecionada", f"{COST_PRODUCTS.get(sr.source_group, sr.source_group)} · {sr.municipality}/{sr.uf} · {sr.reference_month} ({sr.sheet})"),
                    ("Área planejada (ha)", _number(scenario.area_ha)),
                    ("Produtividade de referência (kg/ha)", _number(sr.productivity_kg_ha)),
                    ("Produção de referência (sc60kg)", _number(scenario.quantity_sc60kg)),
                    ("Preço esperado (R$/sc60kg)", _money(scenario.expected_price_brl_sc60kg)),
                    ("Receita bruta do cenário", _money(scenario.revenue)),
                    ("Custo variável Conab", _money(scenario.variable_cost)),
                    ("Custo operacional Conab", _money(scenario.operating_cost)),
                    ("Custo total Conab", _money(scenario.total_cost)),
                    ("Resultado sobre custo variável", _money(scenario.result_over_variable)),
                    ("Resultado sobre custo operacional", _money(scenario.result_over_operating)),
                    ("Resultado econômico de referência", _money(scenario.result_over_total)),
                    ("Preço de equilíbrio sobre CT (R$/sc60kg)", _money(scenario.break_even_price_brl_sc60kg)),
                    (
                        "Produtividade de equilíbrio sobre CT (sc60kg/ha)",
                        "Indefinido" if scenario.break_even_yield_sc60kg_ha is None else _number(scenario.break_even_yield_sc60kg_ha),
                    ),
                ),
            )
        )
        parts.append(
            '<p class="note">Cenário condicional com a produtividade e os custos por hectare originais da referência selecionada; '
            'não ajusta o custo automaticamente para outras produtividades nem equivale a fluxo de caixa.</p></div></section>'
        )

    parts.append('<footer><p>Relatório local gerado offline pelo AgroFinBR. Confira unidades, localidade, safra, metodologia Conab e direitos de uso das fontes originais.</p></footer></body></html>')
    return "\n".join(parts)


def _validate_report_title(title: str | None, default: str) -> str:
    if title is None:
        return default
    if not isinstance(title, str) or any(ord(ch) < 32 for ch in title):
        raise ValueError("Invalid title.")
    heading = title.strip()
    if not heading or len(heading) > 140:
        raise ValueError("Invalid title.")
    return heading


def _signed_bar_rows_and_scale(items: Sequence[tuple[str, Decimal]]) -> tuple[str, list[str]]:
    """Build signed horizontal bar rows and common scale text under prec=40."""
    with localcontext() as ctx:
        ctx.prec = 40
        coerced = [(label, _as_decimal(val)) for label, val in items]
        max_abs = max((val.copy_abs() for _, val in coerced), default=Decimal(0))
        if max_abs == 0:
            scale_note = "Todos os resultados são R$ 0,00."
        else:
            scale_note = f"Escala comum: {_money(max_abs.copy_negate())} a {_money(max_abs)}."

        chart_rows = []
        for label, val in coerced:
            if max_abs == 0 or val == 0:
                left, width, cls = 50.0, 0.0, "bar"
            elif val > 0:
                left = 50.0
                width = float(val / max_abs * 50)
                cls = "bar"
            else:
                width = float(abs(val) / max_abs * 50)
                left = 50.0 - width
                cls = "bar loss"
            chart_rows.append(
                f'<div class="chartrow"><span>{escape(label)}</span>'
                '<div class="barcell">'
                f'<div class="track" aria-hidden="true"><div class="zero"></div>'
                f'<div class="{cls}" style="left:{left:.6f}%;width:{width:.6f}%"></div></div>'
                f'<span class="value">{escape(_money(val))}</span>'
                '</div></div>'
            )
    return scale_note, chart_rows


def hedge_report_html(result: HedgeResult, *, title: str | None = None) -> str:
    """Render a standalone printable HTML report for an illustrative hedge scenario."""
    if not isinstance(result, HedgeResult):
        raise ValueError("Expected HedgeResult.")
    heading = _validate_report_title(title, "Cenário de hedge agropecuário")

    unit_label = "@" if result.contract == "BGI" else "sc 60 kg"
    side_label = "Venda (produtor)" if result.side == "sell" else "Compra (insumo)"
    option_label = "Put" if result.side == "sell" else "Call"

    def _opt_money(v):
        return "Não aplicável" if v is None else _money(v)

    def _opt_limit(v):
        return "Não aplicável neste cenário" if v is None else _money(v) + f"/{unit_label}"

    with localcontext() as ctx:
        ctx.prec = 40
        unhedged_gap = result.unhedged_result - result.target_result
    scale_note, chart_rows = _signed_bar_rows_and_scale((
        ("Sem hedge", result.unhedged_result),
        ("Futuro", result.futures_result),
        (f"Opção ({option_label})", result.option_result),
    ))

    sizing_cards = [
        ("Contrato / lote", f"{result.contract} ({result.contract_units} {unit_label}/contrato)"),
        ("Operação", side_label),
        ("Contratos dimensionados", str(result.contracts)),
        ("Volume protegido", f"{_number(result.protected_units)} {unit_label}"),
        ("Cobertura sobre previsto", f"{_number(result.coverage_expected_pct)}%"),
        ("Cobertura sobre conservador", f"{_number(result.coverage_conservative_pct)}%"),
    ]
    if result.coverage_actual_pct is not None:
        sizing_cards.append(("Cobertura sobre realizado", f"{_number(result.coverage_actual_pct)}%"))
    sizing_cards.extend((
        ("Volume descoberto", f"{_number(result.unprotected_actual_units)} {unit_label}"),
        ("Excesso protegido (over-hedge)", f"{_number(result.excess_units)} {unit_label}"),
    ))
    cards_html = "".join(
        f'<div class="metric"><span>{escape(label)}</span><strong>{escape(value)}</strong></div>'
        for label, value in sizing_cards
    )

    parts = [
        '<!doctype html><html lang="pt-BR"><head><meta charset="utf-8">',
        '<meta name="viewport" content="width=device-width,initial-scale=1">',
        '<meta name="referrer" content="no-referrer">',
        '<meta http-equiv="Content-Security-Policy" content="default-src \'none\'; style-src \'unsafe-inline\'; object-src \'none\'; base-uri \'none\'; form-action \'none\'">',
        f'<title>AgroFinBR | {escape(heading)}</title>',
        '<style>'
        ':root{color-scheme:light;--ink:#172d27;--muted:#52665a;--line:#c6d3cb;--accent:#236b45;--loss:#a33135;--warn:#9a5b13}'
        '*{box-sizing:border-box}body{font:15px/1.5 system-ui,sans-serif;color:var(--ink);margin:24px auto;padding:0 16px;max-width:1050px}'
        'h1,h2,h3{line-height:1.2}h2{border-bottom:2px solid #396653;padding-bottom:6px;margin-top:32px}'
        '.metrics{display:flex;flex-wrap:wrap;gap:10px;margin:12px 0 18px}'
        '.metric{flex:1 1 180px;display:flex;flex-direction:column;justify-content:space-between;border:1px solid var(--line);border-radius:8px;padding:10px 12px;background:#fafcfa}'
        '.metric span{font-size:.85rem;color:var(--muted)}.metric strong{font-size:1.05rem;font-variant-numeric:tabular-nums;margin-top:4px}'
        'table{width:100%;border-collapse:collapse;margin:12px 0 20px;font-variant-numeric:tabular-nums}'
        'th,td{padding:8px;border:1px solid var(--line);text-align:right;overflow-wrap:anywhere}th:first-child,td:first-child{text-align:left}'
        'th{background:#e9f0eb}tbody tr:nth-child(even){background:#f7faf8}p{max-width:85ch}'
        '.note{border-left:3px solid var(--accent);padding-left:10px;color:var(--muted)}'
        '.warn{border-left:4px solid var(--warn);padding:8px 12px;background:#fffaf2;color:#5c370b}'
        '.scroll{overflow-x:auto}.scroll:focus-visible{outline:3px solid var(--accent);outline-offset:1px}'
        '.chart-key{display:flex;flex-wrap:wrap;align-items:center;gap:.5rem 1.25rem;margin:.75rem 0}'
        '.chart-key-item{display:inline-flex;align-items:center;gap:.5rem;font-weight:600;font-size:.9rem}'
        '.chart-sample{display:inline-block;width:36px;height:12px;border-radius:3px;flex:none;background:var(--accent)}'
        '.chart-sample.loss-sample{background:var(--loss)}'
        '.chart-sample.zero-sample{background:linear-gradient(to right,transparent calc(50% - .5px),#82958a calc(50% - .5px),#82958a calc(50% + .5px),transparent calc(50% + .5px));height:20px}'
        '.chartrow{display:grid;grid-template-columns:130px 1fr;gap:12px;align-items:center;margin:10px 0}'
        '.chartrow>*,.barcell{min-width:0;overflow-wrap:anywhere}'
        '.track{height:18px;position:relative;background:#edf3ed;border-radius:3px}'
        '.zero{position:absolute;height:100%;left:50%;border-left:1px solid #8c9c90}'
        '.bar{position:absolute;top:2px;bottom:2px;background:var(--accent);border-radius:2px}.bar.loss{background:var(--loss)}'
        '.value{font-size:.84rem;display:block;text-align:right;font-variant-numeric:tabular-nums}'
        '@media(max-width:540px){.chartrow{grid-template-columns:1fr;gap:6px}}'
        '@media print{body{margin:0;max-width:none;font-size:10pt}thead{display:table-header-group}tr,.metric{break-inside:avoid}h2,h3{break-after:avoid}.scroll{overflow:visible}}'
        '</style></head><body>',
        f'<header><h1>{escape(heading)}</h1>'
        '<p>AgroFinBR · relatório ilustrativo de hedge e estresse de caixa · valores em BRL</p></header>',
        '<p class="note">Simulação determinística no vencimento comparando exposição sem hedge, contratos futuros e opção simples (alternativas independentes). '
        'Não representa cotação ao vivo, chamada oficial de margem ou recomendação financeira.</p>',
    ]

    parts.append(f'<section><h2>1. Dimensionamento e cobertura</h2><div class="metrics">{cards_html}</div>')
    if result.coverage_actual_pct is None:
        parts.append(
            '<p class="note">Cobertura percentual sobre o volume realizado e preços efetivos não se aplicam porque a exposição física realizada é zero.</p>'
        )
    if result.excess_units > 0:
        parts.append(
            f'<p class="warn">Atenção: o volume protegido em contratos excede a exposição física realizada em '
            f'{escape(_number(result.excess_units))} {escape(unit_label)} (over-hedge).</p>'
        )
    parts.append('</section>')

    parts.append('<section><h2>2. Comparação econômica no vencimento</h2>')
    parts.append('<div class="scroll" tabindex="0" role="region" aria-label="Comparação econômica das estratégias de hedge">')
    parts.append(_table(
        ("Estratégia", "Resultado líquido", f"Preço efetivo (R$/{unit_label})", "Diferença para a meta"),
        (
            ("Sem hedge", _money(result.unhedged_result), _opt_money(result.unhedged_effective_price), _money(unhedged_gap)),
            ("Futuro", _money(result.futures_result), _opt_money(result.futures_effective_price), _money(result.futures_target_gap)),
            (f"Opção ({option_label})", _money(result.option_result), _opt_money(result.option_effective_price), _money(result.option_target_gap)),
        ),
    ))
    parts.append('</div><h3>Comparação gráfica do resultado líquido</h3>')
    parts.append(
        '<div class="chart-key" id="chart-key" aria-label="Legenda das barras de resultado">'
        '<span class="chart-key-item"><span class="chart-sample" aria-hidden="true"></span>Resultado positivo</span>'
        '<span class="chart-key-item"><span class="chart-sample loss-sample" aria-hidden="true"></span>Resultado negativo</span>'
        '<span class="chart-key-item"><span class="chart-sample zero-sample" aria-hidden="true"></span>Zero</span>'
        '</div>'
    )
    parts.append(f'<p id="chart-scale" class="note">{escape(scale_note)}</p>')
    parts.append(
        '<div id="hedge-chart" role="group" aria-label="Comparação gráfica do resultado líquido no vencimento" aria-describedby="chart-key chart-scale">'
        + "".join(chart_rows)
        + '</div>'
    )
    parts.append('<h3>Detalhamento no vencimento e limites</h3>')
    parts.append('<div class="scroll" tabindex="0" role="region" aria-label="Detalhamento financeiro do hedge">')
    parts.append(_table(
        ("Indicador", "Valor"),
        (
            (f"Preço físico de referência (R$/{unit_label})", _money(result.spot_price)),
            (f"Base local (R$/{unit_label})", _money(result.basis)),
            ("Ajuste líquido no futuro", _money(result.futures_adjustment)),
            (f"Payoff bruto da opção ({option_label})", _money(result.option_gross_payoff)),
            ("Prêmio total pago na opção", _money(result.option_premium_total)),
            ("Resultado líquido da opção", _money(result.option_net_payoff)),
            ("Meta de resultado declarada", _money(result.target_result)),
            (f"Prêmio máximo da opção para atingir a meta", _opt_limit(result.max_option_premium_for_target)),
            (f"Prêmio máximo da opção vs. sem hedge", _opt_limit(result.max_option_premium_vs_unhedged)),
        ),
    ))
    parts.append('</div></section>')

    parts.append('<section><h2>3. Estresse de caixa e margem</h2>')
    parts.append('<div class="scroll" tabindex="0" role="region" aria-label="Estresse de caixa e margem do hedge">')
    parts.append(_table(
        ("Indicador de caixa", "Valor"),
        (
            ("Garantia / margem inicial informada", _money(result.collateral_input_total)),
            ("Ajuste adverso simulado no futuro", _money(result.adverse_adjustment_stress)),
            ("Necessidade bruta de caixa no futuro", _money(result.futures_cash_stress)),
            ("Insuficiência de caixa simulada no futuro", _money(result.futures_cash_shortfall)),
            ("Desembolso inicial na opção (prêmio + taxas)", _money(result.option_cash_outlay)),
            ("Insuficiência de caixa simulada na opção", _money(result.option_cash_shortfall)),
        ),
    ))
    parts.append(
        '</div><p class="note">O estresse bruto de caixa soma garantia inicial informada, taxas e movimento adverso ilustrativo no futuro; '
        'não representa chamada oficial de margem diária da B3 ou perda máxima possível.</p></section>'
    )
    parts.append(
        '<footer><p>Simulação ilustrativa em reais gerada offline pelo AgroFinBR. '
        'Confira lotes contratuais, ajustes diários, base regional, corretagem e regras da bolsa antes de operar.</p></footer></body></html>'
    )
    return "\n".join(parts)


def market_profile_html(profiles: Sequence[PriceProfile], *, title: str | None = None) -> str:
    """Render a standalone printable HTML report for independent historical price profiles."""
    if isinstance(profiles, (str, bytes)) or not isinstance(profiles, Sequence):
        raise ValueError("Expected a sequence of PriceProfile.")
    for item in profiles:
        if not isinstance(item, PriceProfile):
            raise ValueError("Expected PriceProfile entries.")
    heading = _validate_report_title(title, "Perfil histórico de preços agropecuários")

    parts = [
        '<!doctype html><html lang="pt-BR"><head><meta charset="utf-8">',
        '<meta name="viewport" content="width=device-width,initial-scale=1">',
        '<meta name="referrer" content="no-referrer">',
        '<meta http-equiv="Content-Security-Policy" content="default-src \'none\'; style-src \'unsafe-inline\'; object-src \'none\'; base-uri \'none\'; form-action \'none\'">',
        f'<title>AgroFinBR | {escape(heading)}</title>',
        '<style>'
        ':root{color-scheme:light;--ink:#172d27;--muted:#52665a;--line:#c6d3cb;--accent:#236b45}'
        '*{box-sizing:border-box}body{font:15px/1.5 system-ui,sans-serif;color:var(--ink);margin:24px auto;padding:0 16px;max-width:1160px}'
        'h1,h2{line-height:1.2}h2{border-bottom:2px solid #396653;padding-bottom:6px;margin-top:28px}'
        'table{width:100%;border-collapse:collapse;margin:12px 0 20px;font-variant-numeric:tabular-nums}'
        'th,td{padding:8px;border:1px solid var(--line);text-align:right;overflow-wrap:anywhere}'
        'th:nth-child(-n+4),td:nth-child(-n+4){text-align:left}'
        'th{background:#e9f0eb}tbody tr:nth-child(even){background:#f7faf8}p{max-width:85ch}'
        '.note{border-left:3px solid var(--accent);padding-left:10px;color:var(--muted)}'
        '.scroll{overflow-x:auto}.scroll:focus-visible{outline:3px solid var(--accent);outline-offset:1px}'
        '@media print{body{margin:0;max-width:none;font-size:9.5pt}thead{display:table-header-group}tr{break-inside:avoid}h2{break-after:avoid}.scroll{overflow:visible}}'
        '</style></head><body>',
        f'<header><h1>{escape(heading)}</h1>'
        '<p>AgroFinBR · relatório local de séries históricas · valores conforme arquivo de entrada</p></header>',
        '<p class="note">Estatísticas descritivas históricas por série independente. Não constituem previsão, recomendação de compra/venda ou volatilidade anualizada; '
        'não compare dispersões entre frequências distintas.</p>',
    ]

    if not profiles:
        parts.append(
            '<section><h2>Séries analisadas</h2>'
            '<p class="note">Nenhuma série de preço foi fornecida para compor o perfil histórico. Nenhuma tabela vazia foi gerada.</p></section>'
        )
    else:
        rows = []
        for p in profiles:
            quantiles = (
                "—"
                if p.p10 is None or p.median is None or p.p90 is None
                else f"{_number(p.p10)} / {_number(p.median)} / {_number(p.p90)}"
            )
            drawdown = (
                "—"
                if p.current_drawdown_pct is None or p.maximum_drawdown_pct is None
                else f"{_number(p.current_drawdown_pct)}% / {_number(p.maximum_drawdown_pct)}%"
            )
            rows.append(
                (
                    p.product,
                    f"{p.market} ({p.unit})",
                    f"{p.source} · {p.kind} · {p.frequency}",
                    f"{p.first_date} a {p.latest_date} ({p.observations})",
                    _number(p.last_price),
                    "—" if p.rank_pct is None else _number(p.rank_pct) + "%",
                    quantiles,
                    "—" if p.mean_last_12 is None else _number(p.mean_last_12),
                    drawdown,
                    "—" if p.observed_return_sd_pct is None else f"{_number(p.observed_return_sd_pct)}% ({p.observed_return_count})",
                )
            )
        parts.append('<section><h2>Séries analisadas</h2><div class="scroll" tabindex="0" role="region" aria-label="Tabela de perfil histórico de preços">')
        parts.append(
            _table(
                (
                    "Produto",
                    "Praça / unidade",
                    "Fonte · nível · freq.",
                    "Período (obs.)",
                    "Último preço",
                    "Posição (%)",
                    "P10 / Mediana / P90",
                    "Média 12 obs.",
                    "Recuo atual / máx.",
                    "Dispersão var. (n)",
                ),
                rows,
            )
        )
        parts.append('</div></section>')

    parts.append('<footer><p>Relatório local gerado offline pelo AgroFinBR. Preserve unidades, moeda e frequência ao interpretar cada série.</p></footer></body></html>')
    return "\n".join(parts)


def whole_farm_report_html(result: WholeFarmResult, *, title: str | None = None) -> str:
    """Render a standalone printable HTML report for a consolidated whole-farm budget."""
    if not isinstance(result, WholeFarmResult):
        raise ValueError("Expected WholeFarmResult.")
    heading = _validate_report_title(title, "Consolidação econômica da propriedade")

    cards = [
        ("Receita externa", _money(result.external_revenue)),
        ("Transferências internas eliminadas", _money(result.eliminated_internal_transfers)),
        ("COE consolidado", _money(result.coe)),
        ("COT consolidado", _money(result.cot)),
        ("CT consolidado", _money(result.ct)),
        ("Margem bruta", _money(result.gross_margin)),
        ("Margem líquida", _money(result.net_margin)),
        ("Lucro econômico", _money(result.economic_profit)),
    ]
    if result.economic_margin_pct is not None:
        cards.append(("Margem econômica", _number(result.economic_margin_pct) + "%"))
    cards_html = "".join(
        f'<div class="metric"><span>{escape(label)}</span><strong>{escape(value)}</strong></div>'
        for label, value in cards
    )

    scale_note, chart_rows = _signed_bar_rows_and_scale(
        tuple((act.code, act.economic_profit) for act in result.activities)
    )
    sc = result.shared_costs

    parts = [
        '<!doctype html><html lang="pt-BR"><head><meta charset="utf-8">',
        '<meta name="viewport" content="width=device-width,initial-scale=1">',
        '<meta name="referrer" content="no-referrer">',
        '<meta http-equiv="Content-Security-Policy" content="default-src \'none\'; style-src \'unsafe-inline\'; object-src \'none\'; base-uri \'none\'; form-action \'none\'">',
        f'<title>AgroFinBR | {escape(heading)}</title>',
        '<style>'
        ':root{color-scheme:light;--ink:#172d27;--muted:#52665a;--line:#c6d3cb;--accent:#236b45;--loss:#a33135}'
        '*{box-sizing:border-box}body{font:15px/1.5 system-ui,sans-serif;color:var(--ink);margin:24px auto;padding:0 16px;max-width:1160px}'
        'h1,h2,h3{line-height:1.2}h2{border-bottom:2px solid #396653;padding-bottom:6px;margin-top:28px}'
        '.metrics{display:flex;flex-wrap:wrap;gap:10px;margin:12px 0 18px}'
        '.metric{flex:1 1 180px;display:flex;flex-direction:column;justify-content:space-between;border:1px solid var(--line);border-radius:8px;padding:10px 12px;background:#fafcfa}'
        '.metric span{font-size:.85rem;color:var(--muted)}.metric strong{font-size:1.05rem;font-variant-numeric:tabular-nums;margin-top:4px}'
        'table{width:100%;border-collapse:collapse;margin:12px 0 20px;font-variant-numeric:tabular-nums}'
        'th,td{padding:8px;border:1px solid var(--line);text-align:right;overflow-wrap:anywhere}th:first-child,td:first-child{text-align:left}'
        'th{background:#e9f0eb}tbody tr:nth-child(even){background:#f7faf8}p{max-width:85ch}'
        '.note{border-left:3px solid var(--accent);padding-left:10px;color:var(--muted)}'
        '.scroll{overflow-x:auto}.scroll:focus-visible{outline:3px solid var(--accent);outline-offset:1px}'
        '.chart-key{display:flex;flex-wrap:wrap;align-items:center;gap:.5rem 1.25rem;margin:.75rem 0}'
        '.chart-key-item{display:inline-flex;align-items:center;gap:.5rem;font-weight:600;font-size:.9rem}'
        '.chart-sample{display:inline-block;width:36px;height:12px;border-radius:3px;flex:none;background:var(--accent)}'
        '.chart-sample.loss-sample{background:var(--loss)}'
        '.chart-sample.zero-sample{background:linear-gradient(to right,transparent calc(50% - .5px),#82958a calc(50% - .5px),#82958a calc(50% + .5px),transparent calc(50% + .5px));height:20px}'
        '.chartrow{display:grid;grid-template-columns:130px 1fr;gap:12px;align-items:center;margin:10px 0}'
        '.chartrow>*,.barcell{min-width:0;overflow-wrap:anywhere}'
        '.track{height:18px;position:relative;background:#edf3ed;border-radius:3px}'
        '.zero{position:absolute;height:100%;left:50%;border-left:1px solid #8c9c90}'
        '.bar{position:absolute;top:2px;bottom:2px;background:var(--accent);border-radius:2px}.bar.loss{background:var(--loss)}'
        '.value{font-size:.84rem;display:block;text-align:right;font-variant-numeric:tabular-nums}'
        '@media(max-width:540px){.chartrow{grid-template-columns:1fr;gap:6px}}'
        '@media print{body{margin:0;max-width:none;font-size:9.5pt}thead{display:table-header-group}tr,.metric{break-inside:avoid}h2,h3{break-after:avoid}.scroll{overflow:visible}}'
        '</style></head><body>',
        f'<header><h1>{escape(heading)}</h1>'
        '<p>AgroFinBR · relatório econômico consolidado · eliminação de transferências internas</p></header>',
        '<p class="note">Resultados econômicos nominais por atividade e consolidado da propriedade. '
        'Transferências internas declaradas são eliminadas na consolidação e não constituem fluxo de caixa nem lucro contábil.</p>',
    ]

    parts.append(f'<section><h2>1. Consolidado da propriedade</h2><div class="metrics">{cards_html}</div>')
    if result.economic_margin_pct is None:
        parts.append('<p class="note">Margem econômica não aplicável porque a receita externa consolidada é zero.</p>')
    parts.append(
        f'<p class="note">Custos compartilhados alocados ({escape(result.allocation_basis)}): '
        f'COE {escape(_money(sc.coe))}, acréscimos COT {escape(_money(sc.cot_additions))} e '
        f'acréscimos CT {escape(_money(sc.ct_additions))}.</p></section>'
    )

    parts.append('<section><h2>2. Resultado econômico por atividade</h2>')
    parts.append(
        '<div class="chart-key" id="chart-key" aria-label="Legenda do lucro econômico por atividade">'
        '<span class="chart-key-item"><span class="chart-sample" aria-hidden="true"></span>Lucro econômico positivo</span>'
        '<span class="chart-key-item"><span class="chart-sample loss-sample" aria-hidden="true"></span>Lucro econômico negativo</span>'
        '<span class="chart-key-item"><span class="chart-sample zero-sample" aria-hidden="true"></span>Zero</span>'
        '</div>'
    )
    parts.append(f'<p id="chart-scale" class="note">{escape(scale_note)}</p>')
    parts.append(
        '<div id="wholefarm-chart" role="group" aria-label="Lucro econômico por atividade" aria-describedby="chart-key chart-scale">'
        + "".join(chart_rows)
        + '</div>'
    )
    parts.append('<h3>Detalhamento por atividade</h3>')
    parts.append('<div class="scroll" tabindex="0" role="region" aria-label="Tabela detalhada das atividades consolidadas">')
    parts.append(_table(
        ("Atividade", "Receita externa", "Receita interna", "Insumo interno", "COE", "COT", "CT", "Margem bruta", "Margem líquida", "Lucro econômico"),
        tuple(
            (
                a.code,
                _money(a.external_revenue),
                _money(a.internal_revenue),
                _money(a.internal_input_cost),
                _money(a.coe),
                _money(a.cot),
                _money(a.ct),
                _money(a.gross_margin),
                _money(a.net_margin),
                _money(a.economic_profit),
            )
            for a in result.activities
        ),
    ))
    parts.append('</div></section>')
    parts.append('<footer><p>Relatório local gerado offline pelo AgroFinBR. Estoques, aquisições de capital e fluxos de dívida devem ser analisados em separado.</p></footer></body></html>')
    return "\n".join(parts)


def financial_diagnosis_report_html(diagnosis: FinancialDiagnosis, *, title: str | None = None) -> str:
    """Render a standalone printable HTML report for annual balance-sheet and income diagnosis."""
    if not isinstance(diagnosis, FinancialDiagnosis):
        raise ValueError("Expected FinancialDiagnosis.")
    heading = _validate_report_title(title, "Diagnóstico financeiro anual da propriedade")

    def _opt_num(v):
        return "Não aplicável" if v is None else _number(v)

    def _opt_pct(v):
        return "Não aplicável" if v is None else _number(v) + "%"

    op, cl = diagnosis.opening, diagnosis.closing
    ob, cb = op.balances, cl.balances

    parts = [
        '<!doctype html><html lang="pt-BR"><head><meta charset="utf-8">',
        '<meta name="viewport" content="width=device-width,initial-scale=1">',
        '<meta name="referrer" content="no-referrer">',
        '<meta http-equiv="Content-Security-Policy" content="default-src \'none\'; style-src \'unsafe-inline\'; object-src \'none\'; base-uri \'none\'; form-action \'none\'">',
        f'<title>AgroFinBR | {escape(heading)}</title>',
        '<style>'
        ':root{color-scheme:light;--ink:#172d27;--muted:#52665a;--line:#c6d3cb;--accent:#236b45}'
        '*{box-sizing:border-box}body{font:15px/1.5 system-ui,sans-serif;color:var(--ink);margin:24px auto;padding:0 16px;max-width:1050px}'
        'h1,h2{line-height:1.2}h2{border-bottom:2px solid #396653;padding-bottom:6px;margin-top:28px}'
        'table{width:100%;border-collapse:collapse;margin:12px 0 20px;font-variant-numeric:tabular-nums}'
        'th,td{padding:8px;border:1px solid var(--line);text-align:right;overflow-wrap:anywhere}th:first-child,td:first-child{text-align:left}'
        'th{background:#e9f0eb}tbody tr:nth-child(even){background:#f7faf8}p{max-width:85ch}'
        '.note{border-left:3px solid var(--accent);padding-left:10px;color:var(--muted)}'
        '.scroll{overflow-x:auto}.scroll:focus-visible{outline:3px solid var(--accent);outline-offset:1px}'
        '@media print{body{margin:0;max-width:none;font-size:10pt}thead{display:table-header-group}tr{break-inside:avoid}h2{break-after:avoid}.scroll{overflow:visible}}'
        '</style></head><body>',
        f'<header><h1>{escape(heading)}</h1>'
        '<p>AgroFinBR · diagnóstico patrimonial e rentabilidade anual · valores declarados pelo usuário</p></header>',
        '<p class="note">Indicadores descritivos simplificados em regime anual. Não constituem escore de crédito, avaliação patrimonial oficial ou parecer contábil.</p>',
    ]

    parts.append('<section><h2>1. Posição patrimonial (Abertura vs. Encerramento)</h2>')
    parts.append('<div class="scroll" tabindex="0" role="region" aria-label="Comparação patrimonial entre abertura e encerramento">')
    parts.append(_table(
        ("Conta / indicador patrimonial", "Abertura", "Encerramento"),
        (
            ("Ativo circulante", _money(ob.current_assets), _money(cb.current_assets)),
            ("Ativo não circulante", _money(ob.noncurrent_assets), _money(cb.noncurrent_assets)),
            ("Ativo total", _money(op.assets), _money(cl.assets)),
            ("Passivo circulante", _money(ob.current_liabilities), _money(cb.current_liabilities)),
            ("Passivo não circulante", _money(ob.noncurrent_liabilities), _money(cb.noncurrent_liabilities)),
            ("Passivo total", _money(op.liabilities), _money(cl.liabilities)),
            ("Patrimônio líquido", _money(op.equity), _money(cl.equity)),
            ("Capital de giro", _money(op.working_capital), _money(cl.working_capital)),
            ("Liquidez corrente", _opt_num(op.current_ratio), _opt_num(cl.current_ratio)),
            ("Endividamento (Passivo / Ativo)", _opt_pct(op.debt_to_assets_pct), _opt_pct(cl.debt_to_assets_pct)),
            ("Patrimônio / Ativo", _opt_pct(op.equity_to_assets_pct), _opt_pct(cl.equity_to_assets_pct)),
            ("Passivo / Patrimônio", _opt_pct(op.debt_to_equity_pct), _opt_pct(cl.debt_to_equity_pct)),
        ),
    ))
    parts.append('</div></section>')

    parts.append('<section><h2>2. Desempenho anual e rentabilidade</h2>')
    parts.append('<div class="scroll" tabindex="0" role="region" aria-label="Indicadores anuais de desempenho e rentabilidade">')
    parts.append(_table(
        ("Indicador anual", "Valor"),
        (
            ("Receita bruta anual", _money(diagnosis.gross_revenue)),
            ("Lucro líquido rural (competência)", _money(diagnosis.net_farm_income)),
            ("Despesa de juros", _money(diagnosis.interest_expense)),
            ("Trabalho / gestão não remunerados", _money(diagnosis.unpaid_labor_management)),
            ("Ativo médio do período", _money(diagnosis.average_assets)),
            ("Patrimônio líquido médio", _money(diagnosis.average_equity)),
            ("Retorno ao ativo", _money(diagnosis.return_to_assets)),
            ("Retorno ao patrimônio", _money(diagnosis.return_to_equity)),
            ("ROA (retorno sobre ativo médio)", _opt_pct(diagnosis.return_on_assets_pct)),
            ("ROE (retorno sobre patrimônio médio)", _opt_pct(diagnosis.return_on_equity_pct)),
            ("Margem operacional sobre receita", _opt_pct(diagnosis.operating_profit_margin_pct)),
            ("Margem líquida rural sobre receita", _opt_pct(diagnosis.net_farm_income_margin_pct)),
            ("Giro do ativo", _opt_num(diagnosis.asset_turnover)),
            ("Capital de giro / receita", _opt_pct(diagnosis.working_capital_to_revenue_pct)),
        ),
    ))
    parts.append('</div></section>')
    parts.append('<footer><p>Relatório local gerado offline pelo AgroFinBR. Mantenha o mesmo critério de avaliação, moeda e regime de competência entre abertura e encerramento.</p></footer></body></html>')
    return "\n".join(parts)


def risk_report_html(result: RiskResult, *, title: str | None = None) -> str:
    """Render a standalone printable HTML report for a single-activity Monte Carlo simulation."""
    if not isinstance(result, RiskResult):
        raise ValueError("Expected RiskResult.")
    heading = _validate_report_title(title, "Simulação de risco Monte Carlo")

    a, s = result.assumptions, result.summary
    cards = (
        ("Média", _money(s.mean)),
        ("Mediana (P50)", _money(s.median)),
        ("P5 (cenário adverso)", _money(s.p05)),
        ("P95 (cenário favorável)", _money(s.p95)),
        ("Média dos 5% piores (CVaR 5%)", _money(s.lower_5pct_mean)),
        ("Fração negativa", _percent(s.fraction_negative)),
        ("Fração positiva", _percent(s.fraction_positive)),
    )
    cards_html = "".join(
        f'<div class="metric"><span>{escape(label)}</span><strong>{escape(value)}</strong></div>'
        for label, value in cards
    )

    scale_note, chart_rows = _signed_bar_rows_and_scale((
        ("Média 5% piores", Decimal(str(s.lower_5pct_mean))),
        ("P5", Decimal(str(s.p05))),
        ("Mediana (P50)", Decimal(str(s.median))),
        ("Média", Decimal(str(s.mean))),
        ("P95", Decimal(str(s.p95))),
    ))

    parts = [
        '<!doctype html><html lang="pt-BR"><head><meta charset="utf-8">',
        '<meta name="viewport" content="width=device-width,initial-scale=1">',
        '<meta name="referrer" content="no-referrer">',
        '<meta http-equiv="Content-Security-Policy" content="default-src \'none\'; style-src \'unsafe-inline\'; object-src \'none\'; base-uri \'none\'; form-action \'none\'">',
        f'<title>AgroFinBR | {escape(heading)}</title>',
        '<style>'
        ':root{color-scheme:light;--ink:#172d27;--muted:#52665a;--line:#c6d3cb;--accent:#236b45;--loss:#a33135}'
        '*{box-sizing:border-box}body{font:15px/1.5 system-ui,sans-serif;color:var(--ink);margin:24px auto;padding:0 16px;max-width:1050px}'
        'h1,h2,h3{line-height:1.2}h2{border-bottom:2px solid #396653;padding-bottom:6px;margin-top:28px}'
        '.metrics{display:flex;flex-wrap:wrap;gap:10px;margin:12px 0 18px}'
        '.metric{flex:1 1 180px;display:flex;flex-direction:column;justify-content:space-between;border:1px solid var(--line);border-radius:8px;padding:10px 12px;background:#fafcfa}'
        '.metric span{font-size:.85rem;color:var(--muted)}.metric strong{font-size:1.05rem;font-variant-numeric:tabular-nums;margin-top:4px}'
        'table{width:100%;border-collapse:collapse;margin:12px 0 20px;font-variant-numeric:tabular-nums}'
        'th,td{padding:8px;border:1px solid var(--line);text-align:right;overflow-wrap:anywhere}th:first-child,td:first-child{text-align:left}'
        'th{background:#e9f0eb}tbody tr:nth-child(even){background:#f7faf8}p{max-width:85ch}'
        '.note{border-left:3px solid var(--accent);padding-left:10px;color:var(--muted)}'
        '.scroll{overflow-x:auto}.scroll:focus-visible{outline:3px solid var(--accent);outline-offset:1px}'
        '.chart-key{display:flex;flex-wrap:wrap;align-items:center;gap:.5rem 1.25rem;margin:.75rem 0}'
        '.chart-key-item{display:inline-flex;align-items:center;gap:.5rem;font-weight:600;font-size:.9rem}'
        '.chart-sample{display:inline-block;width:36px;height:12px;border-radius:3px;flex:none;background:var(--accent)}'
        '.chart-sample.loss-sample{background:var(--loss)}'
        '.chart-sample.zero-sample{background:linear-gradient(to right,transparent calc(50% - .5px),#82958a calc(50% - .5px),#82958a calc(50% + .5px),transparent calc(50% + .5px));height:20px}'
        '.chartrow{display:grid;grid-template-columns:130px 1fr;gap:12px;align-items:center;margin:10px 0}'
        '.chartrow>*,.barcell{min-width:0;overflow-wrap:anywhere}'
        '.track{height:18px;position:relative;background:#edf3ed;border-radius:3px}'
        '.zero{position:absolute;height:100%;left:50%;border-left:1px solid #8c9c90}'
        '.bar{position:absolute;top:2px;bottom:2px;background:var(--accent);border-radius:2px}.bar.loss{background:var(--loss)}'
        '.value{font-size:.84rem;display:block;text-align:right;font-variant-numeric:tabular-nums}'
        '@media(max-width:540px){.chartrow{grid-template-columns:1fr;gap:6px}}'
        '@media print{body{margin:0;max-width:none;font-size:10pt}thead{display:table-header-group}tr,.metric{break-inside:avoid}h2,h3{break-after:avoid}.scroll{overflow:visible}}'
        '</style></head><body>',
        f'<header><h1>{escape(heading)}</h1>'
        '<p>AgroFinBR · simulação exploratória de risco operacional · distribuições triangulares</p></header>',
        '<p class="note">Modelo exploratório de simulação Monte Carlo com distribuições triangulares declaradas pelo usuário. '
        'Não representa previsão calibrada ou escore de crédito.</p>',
    ]

    parts.append('<section><h2>1. Premissas e configuração</h2>')
    parts.append('<div class="scroll" tabindex="0" role="region" aria-label="Premissas triangulares da simulação de risco">')
    parts.append(_table(
        ("Variável", "Mínimo", "Moda", "Máximo"),
        (
            ("Quantidade", _number(a.quantity.low), _number(a.quantity.mode), _number(a.quantity.high)),
            ("Preço (R$/un)", _money(a.price.low), _money(a.price.mode), _money(a.price.high)),
            ("Custo variável (R$/un)", _money(a.variable_cost.low), _money(a.variable_cost.mode), _money(a.variable_cost.high)),
            ("Custo fixo (R$)", _money(a.fixed_cost.low), _money(a.fixed_cost.mode), _money(a.fixed_cost.high)),
        ),
    ))
    parts.append(
        f'</div><p class="note">Acoplamento preço-quantidade: {escape(_number(a.price_quantity_coupling))} · '
        f'Amostras: {result.samples} · Semente: {result.seed} · Gerador: {escape(result.generator)}.</p></section>'
    )

    parts.append(f'<section><h2>2. Distribuição simulada do resultado</h2><div class="metrics">{cards_html}</div>')
    parts.append(
        '<div class="chart-key" id="chart-key" aria-label="Legenda dos percentis simulados">'
        '<span class="chart-key-item"><span class="chart-sample" aria-hidden="true"></span>Resultado positivo</span>'
        '<span class="chart-key-item"><span class="chart-sample loss-sample" aria-hidden="true"></span>Resultado negativo</span>'
        '<span class="chart-key-item"><span class="chart-sample zero-sample" aria-hidden="true"></span>Zero</span>'
        '</div>'
    )
    parts.append(f'<p id="chart-scale" class="note">{escape(scale_note)}</p>')
    parts.append(
        '<div id="risk-chart" role="group" aria-label="Resumo gráfico dos quantis da simulação Monte Carlo" aria-describedby="chart-key chart-scale">'
        + "".join(chart_rows)
        + '</div>'
    )
    parts.append('<h3>Estatísticas da distribuição</h3>')
    parts.append('<div class="scroll" tabindex="0" role="region" aria-label="Estatísticas completas da simulação Monte Carlo">')
    parts.append(_table(
        ("Indicador", "Valor"),
        (
            ("Mínimo simulado", _money(s.minimum)),
            ("P5 (percentil 5%)", _money(s.p05)),
            ("Mediana (P50)", _money(s.median)),
            ("Média simulada", _money(s.mean)),
            ("P95 (percentil 95%)", _money(s.p95)),
            ("Máximo simulado", _money(s.maximum)),
            ("Desvio-padrão amostral", _money(s.sample_stddev)),
            ("Erro padrão Monte Carlo (MCSE)", _money(s.mean_mcse)),
            ("Média dos 5% piores (CVaR 5%)", _money(s.lower_5pct_mean)),
            ("Fração negativa", _percent(s.fraction_negative)),
            ("Fração zero", _percent(s.fraction_zero)),
            ("Fração positiva", _percent(s.fraction_positive)),
        ),
    ))
    parts.append('</div></section>')
    parts.append('<footer><p>Relatório local gerado offline pelo AgroFinBR. Os resultados refletem estritamente as distribuições e correlação informadas pelo usuário.</p></footer></body></html>')
    return "\n".join(parts)


def crop_season_report_html(comparison: CropSeasonComparison, *, title: str | None = None) -> str:
    """Render a standalone printable HTML report for crop-season economics (Base vs. Stress)."""
    if not isinstance(comparison, CropSeasonComparison):
        raise ValueError("Expected CropSeasonComparison.")
    heading = _validate_report_title(title, "Orçamento econômico da safra (Base vs. Estresse)")

    b, s = comparison.base, comparison.stress

    def _opt_money(v):
        return "Não aplicável" if v is None else _money(v)

    def _opt_num(v):
        return "Não aplicável" if v is None else _number(v)

    def _opt_pct(v):
        return "Não aplicável" if v is None else _number(v) + "%"

    scale_note, chart_rows = _signed_bar_rows_and_scale((
        ("Base — COE", b.layers[0].margin_total),
        ("Estresse — COE", s.layers[0].margin_total),
        ("Base — COT", b.layers[1].margin_total),
        ("Estresse — COT", s.layers[1].margin_total),
        ("Base — CT", b.layers[2].margin_total),
        ("Estresse — CT", s.layers[2].margin_total),
    ))

    layer_rows = []
    for scenario_name, res in (("Base", b), ("Estresse", s)):
        for lay in res.layers:
            layer_rows.append((
                f"{scenario_name} · {lay.layer}",
                _money(lay.cost_per_ha),
                _money(lay.total_cost),
                _opt_money(lay.cost_per_sold_unit),
                _opt_num(lay.break_even_yield),
                _money(lay.margin_per_ha),
                _money(lay.margin_total),
            ))

    parts = [
        '<!doctype html><html lang="pt-BR"><head><meta charset="utf-8">',
        '<meta name="viewport" content="width=device-width,initial-scale=1">',
        '<meta name="referrer" content="no-referrer">',
        '<meta http-equiv="Content-Security-Policy" content="default-src \'none\'; style-src \'unsafe-inline\'; object-src \'none\'; base-uri \'none\'; form-action \'none\'">',
        f'<title>AgroFinBR | {escape(heading)}</title>',
        '<style>'
        ':root{color-scheme:light;--ink:#172d27;--muted:#52665a;--line:#c6d3cb;--accent:#236b45;--loss:#a33135}'
        '*{box-sizing:border-box}body{font:15px/1.5 system-ui,sans-serif;color:var(--ink);margin:24px auto;padding:0 16px;max-width:1120px}'
        'h1,h2,h3{line-height:1.2}h2{border-bottom:2px solid #396653;padding-bottom:6px;margin-top:28px}'
        'table{width:100%;border-collapse:collapse;margin:12px 0 20px;font-variant-numeric:tabular-nums}'
        'th,td{padding:8px;border:1px solid var(--line);text-align:right;overflow-wrap:anywhere}th:first-child,td:first-child{text-align:left}'
        'th{background:#e9f0eb}tbody tr:nth-child(even){background:#f7faf8}p{max-width:85ch}'
        '.note{border-left:3px solid var(--accent);padding-left:10px;color:var(--muted)}'
        '.scroll{overflow-x:auto}.scroll:focus-visible{outline:3px solid var(--accent);outline-offset:1px}'
        '.chart-key{display:flex;flex-wrap:wrap;align-items:center;gap:.5rem 1.25rem;margin:.75rem 0}'
        '.chart-key-item{display:inline-flex;align-items:center;gap:.5rem;font-weight:600;font-size:.9rem}'
        '.chart-sample{display:inline-block;width:36px;height:12px;border-radius:3px;flex:none;background:var(--accent)}'
        '.chart-sample.loss-sample{background:var(--loss)}'
        '.chart-sample.zero-sample{background:linear-gradient(to right,transparent calc(50% - .5px),#82958a calc(50% - .5px),#82958a calc(50% + .5px),transparent calc(50% + .5px));height:20px}'
        '.chartrow{display:grid;grid-template-columns:130px 1fr;gap:12px;align-items:center;margin:10px 0}'
        '.chartrow>*,.barcell{min-width:0;overflow-wrap:anywhere}'
        '.track{height:18px;position:relative;background:#edf3ed;border-radius:3px}'
        '.zero{position:absolute;height:100%;left:50%;border-left:1px solid #8c9c90}'
        '.bar{position:absolute;top:2px;bottom:2px;background:var(--accent);border-radius:2px}.bar.loss{background:var(--loss)}'
        '.value{font-size:.84rem;display:block;text-align:right;font-variant-numeric:tabular-nums}'
        '@media(max-width:540px){.chartrow{grid-template-columns:1fr;gap:6px}}'
        '@media print{body{margin:0;max-width:none;font-size:9.5pt}thead{display:table-header-group}tr{break-inside:avoid}h2,h3{break-after:avoid}.scroll{overflow:visible}}'
        '</style></head><body>',
        f'<header><h1>{escape(heading)}</h1>'
        '<p>AgroFinBR · orçamento econômico por camada (COE, COT, CT) · produtividade vendável</p></header>',
        '<p class="note">Análise econômica determinística da safra com custos por hectare fixos no cenário de estresse. '
        'Camadas COE, COT e CT incluem itens não monetários e custo de oportunidade; não representam desembolso de caixa.</p>',
    ]

    parts.append('<section><h2>1. Resumo econômico (Base vs. Estresse)</h2>')
    parts.append('<div class="scroll" tabindex="0" role="region" aria-label="Resumo econômico da safra entre cenário base e estresse">')
    parts.append(_table(
        ("Indicador", "Base", "Estresse"),
        (
            ("Área cultivada (ha)", _number(b.area_ha), _number(s.area_ha)),
            ("Produtividade vendável (un/ha)", _number(b.sold_yield_per_ha), _number(s.sold_yield_per_ha)),
            ("Preço unitário (R$/un)", _money(b.unit_price), _money(s.unit_price)),
            ("Produção vendável total (un)", _number(b.expected_sales_units), _number(s.expected_sales_units)),
            ("Receita por hectare", _money(b.revenue_per_ha), _money(s.revenue_per_ha)),
            ("Receita total", _money(b.total_revenue), _money(s.total_revenue)),
            ("Margem econômica (%)", _opt_pct(b.economic_margin_pct), _opt_pct(s.economic_margin_pct)),
            ("Cobertura dos custos", _COVERAGE_LABELS.get(b.coverage, b.coverage), _COVERAGE_LABELS.get(s.coverage, s.coverage)),
        ),
    ))
    parts.append(
        f'</div><p class="note">Variação do resultado econômico entre base e estresse: '
        f'{escape(_money(comparison.change_in_economic_result))}.</p></section>'
    )

    parts.append('<section><h2>2. Camadas de custo e equilíbrio (COE, COT, CT)</h2>')
    parts.append(
        '<div class="chart-key" id="chart-key" aria-label="Legenda das margens por camada">'
        '<span class="chart-key-item"><span class="chart-sample" aria-hidden="true"></span>Margem positiva</span>'
        '<span class="chart-key-item"><span class="chart-sample loss-sample" aria-hidden="true"></span>Margem negativa</span>'
        '<span class="chart-key-item"><span class="chart-sample zero-sample" aria-hidden="true"></span>Zero</span>'
        '</div>'
    )
    parts.append(f'<p id="chart-scale" class="note">{escape(scale_note)}</p>')
    parts.append(
        '<div id="crop-chart" role="group" aria-label="Margem total por camada de custo em base e estresse" aria-describedby="chart-key chart-scale">'
        + "".join(chart_rows)
        + '</div>'
    )
    parts.append('<h3>Detalhamento por camada</h3>')
    parts.append('<div class="scroll" tabindex="0" role="region" aria-label="Detalhamento das camadas de custo da safra">')
    parts.append(_table(
        ("Cenário · Camada", "Custo/ha", "Custo total", "Custo/un. vendida", "Equilíbrio (un/ha)", "Margem/ha", "Margem total"),
        layer_rows,
    ))
    parts.append('</div></section>')
    parts.append('<footer><p>Relatório local gerado offline pelo AgroFinBR. Separe claramente apuração econômica (COE/COT/CT) de cronograma de recebimentos e pagamentos.</p></footer></body></html>')
    return "\n".join(parts)


def liquidity_report_html(
    base: LiquidityReport,
    stress: LiquidityReport | None = None,
    *,
    title: str | None = None,
) -> str:
    """Render a standalone printable HTML report for 12-month cash liquidity and debt coverage."""
    if not isinstance(base, LiquidityReport):
        raise ValueError("Expected LiquidityReport.")
    if stress is not None and not isinstance(stress, LiquidityReport):
        raise ValueError("Expected LiquidityReport for stress.")
    heading = _validate_report_title(title, "Liquidez sazonal e cobertura de dívida (12 meses)")

    def _months_list(months):
        return "Nenhum" if not months else ", ".join(str(m) for m in months)

    def _opt_cov(v):
        return "Não aplicável" if v is None else _number(v)

    summary_specs = (
        ("Caixa inicial", lambda r: _money(r.opening_cash)),
        ("Reserva mínima declarada", lambda r: _money(r.minimum_reserve)),
        ("Recebimentos", lambda r: _money(r.receipts)),
        ("Custos operacionais", lambda r: _money(r.operating_costs)),
        ("Impostos / retiradas", lambda r: _money(r.taxes_withdrawals)),
        ("Investimentos", lambda r: _money(r.capital_spending)),
        ("Caixa antes da dívida", lambda r: _money(r.cash_before_debt)),
        ("Serviço da dívida", lambda r: _money(r.debt_service)),
        ("Financiamentos / aportes", lambda r: _money(r.financing_inflows)),
        ("Caixa final (mês 12)", lambda r: _money(r.closing_cash)),
        ("Menor saldo no período", lambda r: _money(r.minimum_cash)),
        ("Mês do menor saldo (0 = inicial)", lambda r: str(r.minimum_cash_month)),
        ("Meses abaixo da reserva", lambda r: _months_list(r.months_below_reserve)),
        ("Maior insuficiência frente à reserva", lambda r: _money(r.maximum_reserve_shortfall)),
        ("Caixa inicial mínimo para manter reserva", lambda r: _money(r.required_opening_cash)),
        ("Cobertura simplificada da dívida", lambda r: _opt_cov(r.coverage_ratio)),
    )

    if stress is None:
        summary_headers = ("Indicador de caixa", "Base")
        summary_rows = tuple((label, fn(base)) for label, fn in summary_specs)
        scale_note, chart_rows = _signed_bar_rows_and_scale(
            tuple((f"Mês {r.month}", r.closing_cash) for r in base.rows)
        )
        chart_key_html = (
            '<div class="chart-key" id="chart-key" aria-label="Legenda dos saldos">'
            '<span class="chart-key-item"><span class="chart-sample" aria-hidden="true"></span>Saldo positivo</span>'
            '<span class="chart-key-item"><span class="chart-sample loss-sample" aria-hidden="true"></span>Saldo negativo</span>'
            '<span class="chart-key-item"><span class="chart-sample zero-sample" aria-hidden="true"></span>Zero</span>'
            '</div>'
        )
        chart_header_html = ""
        monthly_headers = ("Mês", "Recebimentos", "Operacional", "Serviço dívida", "Fluxo líquido", "Saldo base", "Insuficiência")
        monthly_rows = tuple(
            (
                str(r.month),
                _money(r.receipts),
                _money(r.operating_costs),
                _money(r.debt_service),
                _money(r.net_cash_flow),
                _money(r.closing_cash),
                _money(r.reserve_shortfall),
            )
            for r in base.rows
        )
    else:
        summary_headers = ("Indicador de caixa", "Base", "Estresse")
        summary_rows = tuple((label, fn(base), fn(stress)) for label, fn in summary_specs)
        with localcontext() as ctx:
            ctx.prec = 40
            all_closing = [r.closing_cash for r in base.rows] + [r.closing_cash for r in stress.rows]
            all_zero = all(v == 0 for v in all_closing)
            scale = Decimal(1) if all_zero else max(abs(v) for v in all_closing)
            scale_note = (
                "Todos os saldos são R$ 0,00."
                if all_zero
                else f"Escala comum: {_money(-scale)} a {_money(scale)}; zero no centro."
            )

            def _bar_cell(val: Decimal, *, is_stress: bool) -> str:
                width = float(abs(val) / scale * 50)
                left = 50 - width if val < 0 else 50
                cls = "bar loss" if val < 0 else ("bar stress" if is_stress else "bar")
                return (
                    '<div class="barcell">'
                    f'<div class="track" aria-hidden="true"><div class="zero"></div>'
                    f'<div class="{cls}" style="left:{left:.6f}%;width:{width:.6f}%"></div></div>'
                    f'<span class="value">{escape(_money(val))}</span></div>'
                )

            chart_rows = [
                f'<div class="chartrow dual"><span>Mês {b_row.month}</span>'
                f'{_bar_cell(b_row.closing_cash, is_stress=False)}'
                f'{_bar_cell(s_row.closing_cash, is_stress=True)}</div>'
                for b_row, s_row in zip(base.rows, stress.rows)
            ]
        chart_key_html = (
            '<div class="chart-key" id="chart-key" aria-label="Legenda dos saldos">'
            '<span class="chart-key-item"><span class="chart-sample" aria-hidden="true"></span>Base positivo</span>'
            '<span class="chart-key-item"><span class="chart-sample stress-sample" aria-hidden="true"></span>Estresse positivo</span>'
            '<span class="chart-key-item"><span class="chart-sample loss-sample" aria-hidden="true"></span>Negativo (ambos)</span>'
            '<span class="chart-key-item"><span class="chart-sample zero-sample" aria-hidden="true"></span>Zero</span>'
            '</div>'
        )
        chart_header_html = '<div class="chartrow dual"><span></span><strong>Base</strong><strong>Estresse</strong></div>'
        monthly_headers = ("Mês", "Recebimentos", "Operacional", "Serviço dívida", "Fluxo líquido", "Saldo base", "Saldo estresse", "Insuficiência estresse")
        monthly_rows = tuple(
            (
                str(b_row.month),
                _money(b_row.receipts),
                _money(b_row.operating_costs),
                _money(b_row.debt_service),
                _money(b_row.net_cash_flow),
                _money(b_row.closing_cash),
                _money(s_row.closing_cash),
                _money(s_row.reserve_shortfall),
            )
            for b_row, s_row in zip(base.rows, stress.rows)
        )

    parts = [
        '<!doctype html><html lang="pt-BR"><head><meta charset="utf-8">',
        '<meta name="viewport" content="width=device-width,initial-scale=1">',
        '<meta name="referrer" content="no-referrer">',
        '<meta http-equiv="Content-Security-Policy" content="default-src \'none\'; style-src \'unsafe-inline\'; object-src \'none\'; base-uri \'none\'; form-action \'none\'">',
        f'<title>AgroFinBR | {escape(heading)}</title>',
        '<style>'
        ':root{color-scheme:light;--ink:#172d27;--muted:#52665a;--line:#c6d3cb;--accent:#236b45;--loss:#a33135}'
        '*{box-sizing:border-box}body{font:15px/1.5 system-ui,sans-serif;color:var(--ink);margin:24px auto;padding:0 16px;max-width:1120px}'
        'h1,h2,h3{line-height:1.2}h2{border-bottom:2px solid #396653;padding-bottom:6px;margin-top:28px}'
        'table{width:100%;border-collapse:collapse;margin:12px 0 20px;font-variant-numeric:tabular-nums}'
        'th,td{padding:8px;border:1px solid var(--line);text-align:right;overflow-wrap:anywhere}th:first-child,td:first-child{text-align:left}'
        'th{background:#e9f0eb}tbody tr:nth-child(even){background:#f7faf8}p{max-width:85ch}'
        '.note{border-left:3px solid var(--accent);padding-left:10px;color:var(--muted)}'
        '.scroll{overflow-x:auto}.scroll:focus-visible{outline:3px solid var(--accent);outline-offset:1px}'
        '.chart-key{display:flex;flex-wrap:wrap;align-items:center;gap:.5rem 1.25rem;margin:.75rem 0}'
        '.chart-key-item{display:inline-flex;align-items:center;gap:.5rem;font-weight:600;font-size:.9rem}'
        '.chart-sample{display:inline-block;width:36px;height:12px;border-radius:3px;flex:none;background:var(--accent)}'
        '.chart-sample.stress-sample{background:#64778f}.chart-sample.loss-sample{background:var(--loss)}'
        '.chart-sample.zero-sample{background:linear-gradient(to right,transparent calc(50% - .5px),#82958a calc(50% - .5px),#82958a calc(50% + .5px),transparent calc(50% + .5px));height:20px}'
        '.chartrow{display:grid;grid-template-columns:80px 1fr;gap:12px;align-items:center;margin:10px 0}'
        '.chartrow.dual{grid-template-columns:72px 1fr 1fr}'
        '.chartrow>*,.barcell{min-width:0;overflow-wrap:anywhere}'
        '.track{height:18px;position:relative;background:#edf3ed;border-radius:3px}'
        '.zero{position:absolute;height:100%;left:50%;border-left:1px solid #8c9c90}'
        '.bar{position:absolute;top:2px;bottom:2px;background:var(--accent);border-radius:2px}'
        '.bar.stress{background:#64778f}.bar.loss{background:var(--loss)}'
        '.value{font-size:.82rem;display:block;text-align:right;font-variant-numeric:tabular-nums}'
        '@media(max-width:540px){.chartrow.dual{gap:6px;grid-template-columns:56px 1fr 1fr}}'
        '@media print{body{margin:0;max-width:none;font-size:9.5pt}thead{display:table-header-group}tr{break-inside:avoid}h2,h3{break-after:avoid}.scroll{overflow:visible}}'
        '</style></head><body>',
        f'<header><h1>{escape(heading)}</h1>'
        '<p>AgroFinBR · orçamento mensal em regime de caixa · sem refinanciamento automático</p></header>',
        '<p class="note">Projeção exclusivamente pelo regime de caixa em 12 meses. Novos financiamentos não compõem a geração operacional antes da dívida.</p>',
    ]

    parts.append('<section><h2>1. Resumo anual de liquidez</h2>')
    parts.append('<div class="scroll" tabindex="0" role="region" aria-label="Resumo anual de liquidez e cobertura">')
    parts.append(_table(summary_headers, summary_rows))
    parts.append('</div></section>')

    parts.append('<section><h2>2. Saldo de caixa ao fim de cada mês (12 meses)</h2>')
    parts.append(chart_key_html)
    parts.append(f'<p id="chart-scale" class="note">{escape(scale_note)}</p>')
    parts.append(chart_header_html)
    parts.append(
        '<div id="liquidity-chart" role="group" aria-label="Saldo de caixa mensal" aria-describedby="chart-key chart-scale">'
        + "".join(chart_rows)
        + '</div>'
    )
    parts.append('<h3>Detalhamento mensal</h3>')
    parts.append('<div class="scroll" tabindex="0" role="region" aria-label="Detalhamento mensal de entradas, saídas e saldos">')
    parts.append(_table(monthly_headers, monthly_rows))
    parts.append('</div></section>')
    parts.append('<footer><p>Relatório local gerado offline pelo AgroFinBR. Simulação em regime de caixa; não substitui análise contratual ou de crédito.</p></footer></body></html>')
    return "\n".join(parts)


def machinery_report_html(comparison: MachineryComparison, *, title: str | None = None) -> str:
    """Render a standalone printable HTML report comparing annual machinery ownership and custom hire."""
    if not isinstance(comparison, MachineryComparison):
        raise ValueError("Expected MachineryComparison.")
    heading = _validate_report_title(title, "Máquinas: frota própria vs. terceirização")

    if comparison.identical_cost_curves:
        eq_label = "Curvas idênticas"
    elif comparison.equal_cost_hours is None:
        eq_label = "Sem ponto de equilíbrio"
    else:
        eq_label = _number(comparison.equal_cost_hours) + " h"

    cards = (
        ("Horas anuais", _number(comparison.annual_hours) + " h"),
        ("Custo anual própria", _money(comparison.ownership_annual_cost)),
        ("Custo anual terceirizada", _money(comparison.custom_annual_cost)),
        ("Diferença (própria − terceirizada)", _money(comparison.difference_owned_minus_custom)),
        ("Custo/hora própria", "Não aplicável" if comparison.ownership_cost_per_hour is None else _money(comparison.ownership_cost_per_hour)),
        ("Custo/hora terceirizada", _money(comparison.custom_cost_per_hour)),
        ("Horas de equilíbrio", eq_label),
    )
    cards_html = "".join(
        f'<div class="metric"><span>{escape(label)}</span><strong>{escape(value)}</strong></div>'
        for label, value in cards
    )

    with localcontext() as ctx:
        ctx.prec = 40
        max_cost = max(comparison.ownership_annual_cost, comparison.custom_annual_cost)
        if max_cost == 0:
            scale_note = "Todos os custos anuais são R$ 0,00."
            bars_spec = (("Custo anual própria", Decimal(0), 0.0, "own"), ("Custo anual terceirizada", Decimal(0), 0.0, "custom"))
        else:
            scale_note = f"Escala comum: R$ 0,00 a {_money(max_cost)}."
            bars_spec = (
                ("Custo anual própria", comparison.ownership_annual_cost, float(comparison.ownership_annual_cost / max_cost * 100), "own"),
                ("Custo anual terceirizada", comparison.custom_annual_cost, float(comparison.custom_annual_cost / max_cost * 100), "custom"),
            )

    bars_html = "".join(
        f'<div class="chartrow"><span>{escape(lbl)}</span>'
        f'<div class="barcell"><div class="track" aria-hidden="true"><div class="fill {cls}" style="width:{w:.6f}%"></div></div>'
        f'<span class="value">{escape(_money(amt))}</span></div></div>'
        for lbl, amt, w, cls in bars_spec
    )

    parts = [
        '<!doctype html><html lang="pt-BR"><head><meta charset="utf-8">',
        '<meta name="viewport" content="width=device-width,initial-scale=1">',
        '<meta name="referrer" content="no-referrer">',
        '<meta http-equiv="Content-Security-Policy" content="default-src \'none\'; style-src \'unsafe-inline\'; object-src \'none\'; base-uri \'none\'; form-action \'none\'">',
        f'<title>AgroFinBR | {escape(heading)}</title>',
        '<style>'
        ':root{color-scheme:light;--ink:#172d27;--muted:#52665a;--line:#c6d3cb;--accent:#236b45;--own:#236b45;--custom:#64778f;--warn:#9a5b13}'
        '*{box-sizing:border-box}body{font:15px/1.5 system-ui,sans-serif;color:var(--ink);margin:24px auto;padding:0 16px;max-width:1050px}'
        'h1,h2,h3{line-height:1.2}h2{border-bottom:2px solid #396653;padding-bottom:6px;margin-top:28px}'
        '.metrics{display:flex;flex-wrap:wrap;gap:10px;margin:12px 0 18px}'
        '.metric{flex:1 1 180px;display:flex;flex-direction:column;justify-content:space-between;border:1px solid var(--line);border-radius:8px;padding:10px 12px;background:#fafcfa}'
        '.metric span{font-size:.85rem;color:var(--muted)}.metric strong{font-size:1.05rem;font-variant-numeric:tabular-nums;margin-top:4px}'
        'table{width:100%;border-collapse:collapse;margin:12px 0 20px;font-variant-numeric:tabular-nums}'
        'th,td{padding:8px;border:1px solid var(--line);text-align:right;overflow-wrap:anywhere}th:first-child,td:first-child{text-align:left}'
        'th{background:#e9f0eb}tbody tr:nth-child(even){background:#f7faf8}p{max-width:85ch}'
        '.note{border-left:3px solid var(--accent);padding-left:10px;color:var(--muted)}'
        '.warn{border-left:4px solid var(--warn);padding:8px 12px;background:#fffaf2;color:#5c370b}'
        '.scroll{overflow-x:auto}.scroll:focus-visible{outline:3px solid var(--accent);outline-offset:1px}'
        '.chart-key{display:flex;flex-wrap:wrap;align-items:center;gap:.5rem 1.25rem;margin:.75rem 0}'
        '.chart-key-item{display:inline-flex;align-items:center;gap:.5rem;font-weight:600;font-size:.9rem}'
        '.chart-sample{display:inline-block;width:36px;height:12px;border-radius:3px;flex:none}'
        '.chart-sample.own{background:var(--own)}.chart-sample.custom{background:var(--custom)}'
        '.chartrow{display:grid;grid-template-columns:180px 1fr;gap:12px;align-items:center;margin:10px 0}'
        '.chartrow>*,.barcell{min-width:0;overflow-wrap:anywhere}'
        '.track{height:18px;position:relative;background:#edf3ed;border-radius:3px}'
        '.fill{position:absolute;left:0;top:0;bottom:0;border-radius:3px}'
        '.fill.own{background:var(--own)}.fill.custom{background:var(--custom)}'
        '.value{font-size:.84rem;display:block;text-align:right;font-variant-numeric:tabular-nums}'
        '@media(max-width:540px){.chartrow{grid-template-columns:1fr;gap:6px}}'
        '@media print{body{margin:0;max-width:none;font-size:9.5pt}thead{display:table-header-group}tr,.metric{break-inside:avoid}h2,h3{break-after:avoid}.scroll{overflow:visible}}'
        '</style></head><body>',
        f'<header><h1>{escape(heading)}</h1>'
        '<p>AgroFinBR · análise econômica simplificada de mecanização</p></header>',
        '<p class="note">Comparação econômica em base anual para trabalho equivalente. Não incorpora financiamento bancário implícito, efeito tributário ou disponibilidade de caixa.</p>',
    ]

    parts.append(f'<section><h2>1. Comparação anual (Própria vs. Terceirizada)</h2><div class="metrics">{cards_html}</div>')
    if comparison.ownership_feasible_by_hours is False:
        parts.append(
            f'<p class="warn">Atenção: as horas anuais informadas ({escape(_number(comparison.annual_hours))} h) '
            f'excedem o limite máximo próprio declarado ({escape(_number(comparison.maximum_own_hours))} h).</p>'
        )
    parts.append(
        '<div class="chart-key" id="chart-key" aria-label="Legenda dos custos anuais">'
        '<span class="chart-key-item"><span class="chart-sample own" aria-hidden="true"></span>Frota própria</span>'
        '<span class="chart-key-item"><span class="chart-sample custom" aria-hidden="true"></span>Serviço terceirizado</span>'
        '</div>'
    )
    parts.append(f'<p id="chart-scale" class="note">{escape(scale_note)}</p>')
    parts.append(
        '<div id="machinery-chart" role="group" aria-label="Comparação do custo anual entre frota própria e terceirização" aria-describedby="chart-key chart-scale">'
        + bars_html
        + '</div></section>'
    )

    parts.append('<section><h2>2. Composição dos custos anuais e horários</h2>')
    parts.append('<div class="scroll" tabindex="0" role="region" aria-label="Composição dos custos da frota própria e terceirizada">')
    parts.append(_table(
        ("Componente", "Valor"),
        (
            ("Depreciação anual", _money(comparison.annual_depreciation)),
            ("Capital médio da máquina", _money(comparison.average_machine_capital)),
            ("Custo de capital anual", _money(comparison.annual_capital_cost)),
            ("Outros custos fixos anuais", _money(comparison.annual_other_fixed_costs)),
            ("Custo fixo total (própria)", _money(comparison.ownership_fixed_cost)),
            ("Combustível por hora", _money(comparison.fuel_per_hour)),
            ("Outros custos operacionais por hora", _money(comparison.other_operating_cost_per_hour)),
            ("Custo variável por hora (própria)", _money(comparison.ownership_variable_per_hour)),
            ("Custo fixo terceirizada", _money(comparison.custom_fixed_cost)),
            ("Custo por hora terceirizada", _money(comparison.custom_cost_per_hour)),
            ("Limite máximo de horas próprias", "Não informado" if comparison.maximum_own_hours is None else _number(comparison.maximum_own_hours) + " h"),
        ),
    ))
    parts.append('</div></section>')
    parts.append('<footer><p>Relatório local gerado offline pelo AgroFinBR. Compare serviços com desempenho operacional, janela e qualidade equivalentes.</p></footer></body></html>')
    return "\n".join(parts)


_IRR_STATUS_LABELS = {
    "ok": "Calculada",
    "no_initial_outflow": "Sem desembolso inicial",
    "nonconventional_cash_flows": "Fluxos não convencionais",
    "no_positive_inflows": "Sem entradas positivas",
    "outside_numeric_range": "Fora da faixa numérica",
}


def investment_report_html(result: InvestmentResult, *, title: str | None = None) -> str:
    """Render a standalone printable HTML report for periodic cash-flow investment analysis."""
    if not isinstance(result, InvestmentResult):
        raise ValueError("Expected InvestmentResult.")
    heading = _validate_report_title(title, "Avaliação de investimento agropecuário")

    irr_label = _IRR_STATUS_LABELS.get(result.irr_status, result.irr_status)
    irr_display = (
        f"{_number(result.internal_rate_of_return_pct)}%"
        if result.internal_rate_of_return_pct is not None
        else f"Não aplicável ({irr_label})"
    )

    def _opt_payback(v):
        if result.rows[0].cash_flow >= 0:
            return "Sem desembolso inicial"
        return "Não recupera" if v is None else f"{_number(v)} períodos"

    cards = (
        ("Taxa de desconto efetiva", f"{_number(result.discount_rate_pct)}%"),
        ("Períodos", str(result.periods)),
        ("VPL (Valor Presente Líquido)", _money(result.net_present_value)),
        ("TIR (Taxa Interna de Retorno)", irr_display),
        ("Payback simples", _opt_payback(result.simple_payback_periods)),
        ("Payback descontado", _opt_payback(result.discounted_payback_periods)),
        ("Recuperação simples mantida até o fim", _opt_payback(result.sustained_simple_payback_periods)),
        ("Recuperação descontada mantida até o fim", _opt_payback(result.sustained_discounted_payback_periods)),
        ("Déficit máximo de caixa", _money(result.peak_cash_deficit)),
        ("Primeiro período do déficit máximo", str(result.peak_cash_deficit_period)
         if result.peak_cash_deficit_period is not None else "Sem déficit"),
        ("Fluxo acumulado nominal", _money(result.final_cash_flow)),
    )
    cards_html = "".join(
        f'<div class="metric"><span>{escape(label)}</span><strong>{escape(value)}</strong></div>'
        for label, value in cards
    )

    scale_note, chart_rows = _signed_bar_rows_and_scale((
        ("Fluxo nominal acumulado", result.final_cash_flow),
        ("VPL (fluxo descontado)", result.net_present_value),
    ))

    parts = [
        '<!doctype html><html lang="pt-BR"><head><meta charset="utf-8">',
        '<meta name="viewport" content="width=device-width,initial-scale=1">',
        '<meta name="referrer" content="no-referrer">',
        '<meta http-equiv="Content-Security-Policy" content="default-src \'none\'; style-src \'unsafe-inline\'; object-src \'none\'; base-uri \'none\'; form-action \'none\'">',
        f'<title>AgroFinBR | {escape(heading)}</title>',
        '<style>'
        ':root{color-scheme:light;--ink:#172d27;--muted:#52665a;--line:#c6d3cb;--accent:#236b45;--loss:#a33135}'
        '*{box-sizing:border-box}body{font:15px/1.5 system-ui,sans-serif;color:var(--ink);margin:24px auto;padding:0 16px;max-width:1050px}'
        'h1,h2,h3{line-height:1.2}h2{border-bottom:2px solid #396653;padding-bottom:6px;margin-top:28px}'
        '.metrics{display:flex;flex-wrap:wrap;gap:10px;margin:12px 0 18px}'
        '.metric{flex:1 1 180px;display:flex;flex-direction:column;justify-content:space-between;border:1px solid var(--line);border-radius:8px;padding:10px 12px;background:#fafcfa}'
        '.metric span{font-size:.85rem;color:var(--muted)}.metric strong{font-size:1.05rem;font-variant-numeric:tabular-nums;margin-top:4px}'
        'table{width:100%;border-collapse:collapse;margin:12px 0 20px;font-variant-numeric:tabular-nums}'
        'th,td{padding:8px;border:1px solid var(--line);text-align:right;overflow-wrap:anywhere}th:first-child,td:first-child{text-align:left}'
        'th{background:#e9f0eb}tbody tr:nth-child(even){background:#f7faf8}p{max-width:85ch}'
        '.note{border-left:3px solid var(--accent);padding-left:10px;color:var(--muted)}'
        '.scroll{overflow-x:auto}.scroll:focus-visible{outline:3px solid var(--accent);outline-offset:1px}'
        '.chart-key{display:flex;flex-wrap:wrap;align-items:center;gap:.5rem 1.25rem;margin:.75rem 0}'
        '.chart-key-item{display:inline-flex;align-items:center;gap:.5rem;font-weight:600;font-size:.9rem}'
        '.chart-sample{display:inline-block;width:36px;height:12px;border-radius:3px;flex:none;background:var(--accent)}'
        '.chart-sample.loss-sample{background:var(--loss)}'
        '.chart-sample.zero-sample{background:linear-gradient(to right,transparent calc(50% - .5px),#82958a calc(50% - .5px),#82958a calc(50% + .5px),transparent calc(50% + .5px));height:20px}'
        '.chartrow{display:grid;grid-template-columns:180px 1fr;gap:12px;align-items:center;margin:10px 0}'
        '.chartrow>*,.barcell{min-width:0;overflow-wrap:anywhere}'
        '.track{height:18px;position:relative;background:#edf3ed;border-radius:3px}'
        '.zero{position:absolute;height:100%;left:50%;border-left:1px solid #8c9c90}'
        '.bar{position:absolute;top:2px;bottom:2px;background:var(--accent);border-radius:2px}.bar.loss{background:var(--loss)}'
        '.value{font-size:.84rem;display:block;text-align:right;font-variant-numeric:tabular-nums}'
        '@media(max-width:540px){.chartrow{grid-template-columns:1fr;gap:6px}}'
        '@media print{body{margin:0;max-width:none;font-size:9.5pt}thead{display:table-header-group}tr,.metric{break-inside:avoid}h2,h3{break-after:avoid}.scroll{overflow:visible}}'
        '</style></head><body>',
        f'<header><h1>{escape(heading)}</h1>'
        '<p>AgroFinBR · fluxo de caixa periódico, VPL, TIR e payback</p></header>',
        '<p class="note">Modelo determinístico simplificado com taxa de desconto efetiva por período. '
        'Não inclui tributos implícitos, capital de giro, valor residual automático ou tarifas de financiamento.</p>',
    ]

    parts.append(f'<section><h2>1. Indicadores de viabilidade</h2><div class="metrics">{cards_html}</div>')
    parts.append('<p class="note">O payback indica a primeira recuperação. A recuperação mantida exige '
                 'saldo acumulado não negativo até o último período informado. O déficit máximo inclui '
                 'o período zero e considera os fluxos sem desconto, com caixa inicial zero.</p>')
    parts.append(
        '<div class="chart-key" id="chart-key" aria-label="Legenda dos fluxos acumulados">'
        '<span class="chart-key-item"><span class="chart-sample" aria-hidden="true"></span>Resultado positivo</span>'
        '<span class="chart-key-item"><span class="chart-sample loss-sample" aria-hidden="true"></span>Resultado negativo</span>'
        '<span class="chart-key-item"><span class="chart-sample zero-sample" aria-hidden="true"></span>Zero</span>'
        '</div>'
    )
    parts.append(f'<p id="chart-scale" class="note">{escape(scale_note)}</p>')
    parts.append(
        '<div id="investment-chart" role="group" aria-label="Comparação entre fluxo acumulado nominal e VPL" aria-describedby="chart-key chart-scale">'
        + "".join(chart_rows)
        + '</div></section>'
    )

    parts.append('<section><h2>2. Cronograma de fluxos de caixa</h2>')
    parts.append('<div class="scroll" tabindex="0" role="region" aria-label="Tabela periódica de fluxos nominais e descontados">')
    parts.append(_table(
        ("Período", "Fluxo nominal", "Fluxo descontado", "Acumulado nominal", "Acumulado descontado"),
        tuple(
            (
                str(r.period),
                _money(r.cash_flow),
                _money(r.discounted_cash_flow),
                _money(r.cumulative_cash_flow),
                _money(r.cumulative_discounted_cash_flow),
            )
            for r in result.rows
        ),
    ))
    parts.append('</div></section>')
    parts.append('<footer><p>Relatório local gerado offline pelo AgroFinBR. Fluxos não convencionais podem não admitir TIR única; examine o perfil completo do VPL.</p></footer></body></html>')
    return "\n".join(parts)


def financing_report_html(result: FinancingResult, *, title: str | None = None) -> str:
    """Render a standalone printable HTML report for PRICE or SAC loan amortization."""
    if not isinstance(result, FinancingResult):
        raise ValueError("Expected FinancingResult.")
    heading = _validate_report_title(title, "Simulação de financiamento (PRICE / SAC)")

    cards = (
        ("Sistema de amortização", result.method),
        ("Principal financiado", _money(result.principal)),
        ("Taxa efetiva mensal", f"{_number(result.monthly_rate_pct)}%"),
        ("Prazo", f"{result.months} meses"),
        ("Juros totais", _money(result.total_interest)),
        ("Total pago", _money(result.total_paid)),
        ("1ª parcela", _money(result.installments[0].payment)),
        ("Última parcela", _money(result.installments[-1].payment)),
    )
    cards_html = "".join(
        f'<div class="metric"><span>{escape(label)}</span><strong>{escape(value)}</strong></div>'
        for label, value in cards
    )

    with localcontext() as ctx:
        ctx.prec = 40
        max_val = max(result.principal, result.total_interest)
        scale_note = f"Escala comum: R$ 0,00 a {_money(max_val)}."
        bars_spec = (
            ("Principal financiado", result.principal, float(result.principal / max_val * 100), "principal"),
            ("Juros totais", result.total_interest, float(result.total_interest / max_val * 100), "interest"),
        )

    bars_html = "".join(
        f'<div class="chartrow"><span>{escape(lbl)}</span>'
        f'<div class="barcell"><div class="track" aria-hidden="true"><div class="fill {cls}" style="width:{w:.6f}%"></div></div>'
        f'<span class="value">{escape(_money(amt))}</span></div></div>'
        for lbl, amt, w, cls in bars_spec
    )

    parts = [
        '<!doctype html><html lang="pt-BR"><head><meta charset="utf-8">',
        '<meta name="viewport" content="width=device-width,initial-scale=1">',
        '<meta name="referrer" content="no-referrer">',
        '<meta http-equiv="Content-Security-Policy" content="default-src \'none\'; style-src \'unsafe-inline\'; object-src \'none\'; base-uri \'none\'; form-action \'none\'">',
        f'<title>AgroFinBR | {escape(heading)}</title>',
        '<style>'
        ':root{color-scheme:light;--ink:#172d27;--muted:#52665a;--line:#c6d3cb;--accent:#236b45;--interest:#b45309}'
        '*{box-sizing:border-box}body{font:15px/1.5 system-ui,sans-serif;color:var(--ink);margin:24px auto;padding:0 16px;max-width:1050px}'
        'h1,h2,h3{line-height:1.2}h2{border-bottom:2px solid #396653;padding-bottom:6px;margin-top:28px}'
        '.metrics{display:flex;flex-wrap:wrap;gap:10px;margin:12px 0 18px}'
        '.metric{flex:1 1 180px;display:flex;flex-direction:column;justify-content:space-between;border:1px solid var(--line);border-radius:8px;padding:10px 12px;background:#fafcfa}'
        '.metric span{font-size:.85rem;color:var(--muted)}.metric strong{font-size:1.05rem;font-variant-numeric:tabular-nums;margin-top:4px}'
        'table{width:100%;border-collapse:collapse;margin:12px 0 20px;font-variant-numeric:tabular-nums}'
        'th,td{padding:8px;border:1px solid var(--line);text-align:right;overflow-wrap:anywhere}th:first-child,td:first-child{text-align:left}'
        'th{background:#e9f0eb}tbody tr:nth-child(even){background:#f7faf8}p{max-width:85ch}'
        '.note{border-left:3px solid var(--accent);padding-left:10px;color:var(--muted)}'
        '.scroll{overflow-x:auto}.scroll:focus-visible{outline:3px solid var(--accent);outline-offset:1px}'
        '.chart-key{display:flex;flex-wrap:wrap;align-items:center;gap:.5rem 1.25rem;margin:.75rem 0}'
        '.chart-key-item{display:inline-flex;align-items:center;gap:.5rem;font-weight:600;font-size:.9rem}'
        '.chart-sample{display:inline-block;width:36px;height:12px;border-radius:3px;flex:none}'
        '.chart-sample.principal{background:var(--accent)}.chart-sample.interest{background:var(--interest)}'
        '.chartrow{display:grid;grid-template-columns:180px 1fr;gap:12px;align-items:center;margin:10px 0}'
        '.chartrow>*,.barcell{min-width:0;overflow-wrap:anywhere}'
        '.track{height:18px;position:relative;background:#edf3ed;border-radius:3px}'
        '.fill{position:absolute;left:0;top:0;bottom:0;border-radius:3px}'
        '.fill.principal{background:var(--accent)}.fill.interest{background:var(--interest)}'
        '.value{font-size:.84rem;display:block;text-align:right;font-variant-numeric:tabular-nums}'
        '@media(max-width:540px){.chartrow{grid-template-columns:1fr;gap:6px}}'
        '@media print{body{margin:0;max-width:none;font-size:9.5pt}thead{display:table-header-group}tr,.metric{break-inside:avoid}h2,h3{break-after:avoid}.scroll{overflow:visible}}'
        '</style></head><body>',
        f'<header><h1>{escape(heading)}</h1>'
        f'<p>AgroFinBR · cronograma mensal sistema {escape(result.method)} · taxa fixa</p></header>',
        '<p class="note">Simulação com liberação integral no momento zero, parcelas mensais sem carência, correção ou tarifas. '
        'Valores calculados antes do arredondamento bancário de cobrança e não representam CET contratual.</p>',
    ]

    parts.append(f'<section><h2>1. Resumo do financiamento</h2><div class="metrics">{cards_html}</div>')
    parts.append(
        '<div class="chart-key" id="chart-key" aria-label="Legenda da composição do financiamento">'
        '<span class="chart-key-item"><span class="chart-sample principal" aria-hidden="true"></span>Principal amortizado</span>'
        '<span class="chart-key-item"><span class="chart-sample interest" aria-hidden="true"></span>Juros acumulados</span>'
        '</div>'
    )
    parts.append(f'<p id="chart-scale" class="note">{escape(scale_note)}</p>')
    parts.append(
        '<div id="financing-chart" role="group" aria-label="Comparação entre principal financiado e juros totais" aria-describedby="chart-key chart-scale">'
        + bars_html
        + '</div></section>'
    )

    parts.append('<section><h2>2. Cronograma mensal de parcelas</h2>')
    parts.append('<div class="scroll" tabindex="0" role="region" aria-label="Tabela mensal de amortização, juros e saldo devedor">')
    parts.append(_table(
        ("Mês", "Saldo inicial", "Amortização", "Juros", "Parcela", "Saldo final"),
        tuple(
            (
                str(r.month),
                _money(r.opening_balance),
                _money(r.amortization),
                _money(r.interest),
                _money(r.payment),
                _money(r.closing_balance),
            )
            for r in result.installments
        ),
    ))
    parts.append('</div></section>')
    parts.append('<footer><p>Relatório local gerado offline pelo AgroFinBR. Confira CET, IOF, seguros e arredondamento com a instituição financeira.</p></footer></body></html>')
    return "\n".join(parts)


def feedlot_report_html(result: FeedlotResult, *, title: str | None = None) -> str:
    """Render a standalone printable HTML report for a single-cycle beef feedlot budget."""
    if not isinstance(result, FeedlotResult):
        raise ValueError("Expected FeedlotResult.")
    heading = _validate_report_title(title, "Orçamento de confinamento / engorda bovina")

    def _opt_money(v):
        return "Não aplicável" if v is None else _money(v)

    def _opt_pct(v):
        return "Não aplicável" if v is None else f"{_number(v)}%"

    cards = (
        ("Cabeças alojadas / vendidas", f"{result.heads_placed} / {result.heads_sold}"),
        ("Perda / mortalidade", f"{_number(result.loss_pct)}%"),
        ("Arrobas vendidas (15 kg carcaça)", f"{_number(result.arrobas_sold)} @"),
        ("Receita líquida", _money(result.net_revenue)),
        ("Custo total", _money(result.total_cost)),
        ("Resultado operacional", _money(result.operating_result)),
        ("Resultado por cabeça alojada", _money(result.result_per_placed_head)),
        ("Margem s/ receita líquida", _opt_pct(result.margin_pct_of_net_revenue)),
        ("Custo por arroba vendida", _opt_money(result.cost_per_sold_arroba)),
        ("Preço bruto de equilíbrio (R$/@)", _opt_money(result.break_even_gross_price_per_arroba)),
    )
    cards_html = "".join(
        f'<div class="metric"><span>{escape(label)}</span><strong>{escape(value)}</strong></div>'
        for label, value in cards
    )

    scale_note, chart_rows = _signed_bar_rows_and_scale((
        ("Receita líquida", result.net_revenue),
        ("Custo total", -result.total_cost),
        ("Resultado operacional", result.operating_result),
    ))

    parts = [
        '<!doctype html><html lang="pt-BR"><head><meta charset="utf-8">',
        '<meta name="viewport" content="width=device-width,initial-scale=1">',
        '<meta name="referrer" content="no-referrer">',
        '<meta http-equiv="Content-Security-Policy" content="default-src \'none\'; style-src \'unsafe-inline\'; object-src \'none\'; base-uri \'none\'; form-action \'none\'">',
        f'<title>AgroFinBR | {escape(heading)}</title>',
        '<style>'
        ':root{color-scheme:light;--ink:#172d27;--muted:#52665a;--line:#c6d3cb;--accent:#236b45;--loss:#a33135}'
        '*{box-sizing:border-box}body{font:15px/1.5 system-ui,sans-serif;color:var(--ink);margin:24px auto;padding:0 16px;max-width:1050px}'
        'h1,h2,h3{line-height:1.2}h2{border-bottom:2px solid #396653;padding-bottom:6px;margin-top:28px}'
        '.metrics{display:flex;flex-wrap:wrap;gap:10px;margin:12px 0 18px}'
        '.metric{flex:1 1 180px;display:flex;flex-direction:column;justify-content:space-between;border:1px solid var(--line);border-radius:8px;padding:10px 12px;background:#fafcfa}'
        '.metric span{font-size:.85rem;color:var(--muted)}.metric strong{font-size:1.05rem;font-variant-numeric:tabular-nums;margin-top:4px}'
        'table{width:100%;border-collapse:collapse;margin:12px 0 20px;font-variant-numeric:tabular-nums}'
        'th,td{padding:8px;border:1px solid var(--line);text-align:right;overflow-wrap:anywhere}th:first-child,td:first-child{text-align:left}'
        'th{background:#e9f0eb}tbody tr:nth-child(even){background:#f7faf8}p{max-width:85ch}'
        '.note{border-left:3px solid var(--accent);padding-left:10px;color:var(--muted)}'
        '.scroll{overflow-x:auto}.scroll:focus-visible{outline:3px solid var(--accent);outline-offset:1px}'
        '.chart-key{display:flex;flex-wrap:wrap;align-items:center;gap:.5rem 1.25rem;margin:.75rem 0}'
        '.chart-key-item{display:inline-flex;align-items:center;gap:.5rem;font-weight:600;font-size:.9rem}'
        '.chart-sample{display:inline-block;width:36px;height:12px;border-radius:3px;flex:none;background:var(--accent)}'
        '.chart-sample.loss-sample{background:var(--loss)}'
        '.chart-sample.zero-sample{background:linear-gradient(to right,transparent calc(50% - .5px),#82958a calc(50% - .5px),#82958a calc(50% + .5px),transparent calc(50% + .5px));height:20px}'
        '.chartrow{display:grid;grid-template-columns:160px 1fr;gap:12px;align-items:center;margin:10px 0}'
        '.chartrow>*,.barcell{min-width:0;overflow-wrap:anywhere}'
        '.track{height:18px;position:relative;background:#edf3ed;border-radius:3px}'
        '.zero{position:absolute;height:100%;left:50%;border-left:1px solid #8c9c90}'
        '.bar{position:absolute;top:2px;bottom:2px;background:var(--accent);border-radius:2px}.bar.loss{background:var(--loss)}'
        '.value{font-size:.84rem;display:block;text-align:right;font-variant-numeric:tabular-nums}'
        '@media(max-width:540px){.chartrow{grid-template-columns:1fr;gap:6px}}'
        '@media print{body{margin:0;max-width:none;font-size:9.5pt}thead{display:table-header-group}tr,.metric{break-inside:avoid}h2,h3{break-after:avoid}.scroll{overflow:visible}}'
        '</style></head><body>',
        f'<header><h1>{escape(heading)}</h1>'
        '<p>AgroFinBR · orçamento determinístico de ciclo único em confinamento · arroba de carcaça = 15 kg</p></header>',
        '<p class="note">Considera arroba de carcaça equivalente a 15 kg (não peso vivo) e apenas os custos informados pelo usuário.</p>',
    ]

    parts.append(f'<section><h2>1. Indicadores zootécnicos e econômicos</h2><div class="metrics">{cards_html}</div>')
    parts.append(
        '<div class="chart-key" id="chart-key" aria-label="Legenda do balanço do lote">'
        '<span class="chart-key-item"><span class="chart-sample" aria-hidden="true"></span>Entrada / resultado positivo</span>'
        '<span class="chart-key-item"><span class="chart-sample loss-sample" aria-hidden="true"></span>Custo / resultado negativo</span>'
        '<span class="chart-key-item"><span class="chart-sample zero-sample" aria-hidden="true"></span>Zero</span>'
        '</div>'
    )
    parts.append(f'<p id="chart-scale" class="note">{escape(scale_note)}</p>')
    parts.append(
        '<div id="feedlot-chart" role="group" aria-label="Comparação entre receita líquida, custo total e resultado operacional" aria-describedby="chart-key chart-scale">'
        + "".join(chart_rows)
        + '</div></section>'
    )

    parts.append('<section><h2>2. Desempenho físico e composição de custos</h2>')
    parts.append('<div class="scroll" tabindex="0" role="region" aria-label="Detalhamento zootécnico e financeiro do lote">')
    parts.append(_table(
        ("Indicador", "Valor"),
        (
            ("Dias-animal acumulados", str(result.animal_days)),
            ("Peso vivo final por cabeça vendida (kg)", _number(result.final_live_weight_kg_per_sold_head)),
            ("Ganho vivo total por cabeça (kg)", _number(result.live_gain_kg_per_sold_head)),
            ("Ganho médio diário (kg/dia)", _number(result.average_daily_gain_kg)),
            ("Carcaça por cabeça vendida (kg)", _number(result.carcass_kg_per_sold_head)),
            ("Aquisição de animais", _money(result.purchase_cost)),
            ("Alimentação", _money(result.feed_cost)),
            ("Outros custos variáveis", _money(result.other_variable_cost)),
            ("Custos fixos / do lote", _money(result.other_lot_cost)),
            ("Receita bruta", _money(result.gross_revenue)),
            ("Deduções de venda", _money(result.sale_deductions)),
        ),
    ))
    parts.append('</div></section>')
    parts.append('<footer><p>Relatório local gerado offline pelo AgroFinBR. Arroba de carcaça fixa em 15 kg; apenas as categorias informadas entram no custo.</p></footer></body></html>')
    return "\n".join(parts)


def dairy_report_html(result: DairyResult, *, title: str | None = None) -> str:
    """Render a standalone printable HTML report for a dairy production period budget."""
    if not isinstance(result, DairyResult):
        raise ValueError("Expected DairyResult.")
    heading = _validate_report_title(title, "Orçamento da pecuária leiteira")

    def _opt_money(v):
        return "Não aplicável" if v is None else _money(v)

    def _opt_pct(v):
        return "Não aplicável" if v is None else f"{_number(v)}%"

    def _opt_num(v, unit=""):
        return "Não aplicável" if v is None else _number(v) + unit

    cards = (
        ("Período", f"{result.days} dias"),
        ("Vacas em lactação (média)", _number(result.average_lactating_cows)),
        ("Leite produzido / vendido", f"{_number(result.liters_produced)} L / {_number(result.liters_sold)} L"),
        ("Receita total", _money(result.total_revenue)),
        ("Custo total", _money(result.total_cost)),
        ("Resultado operacional", _money(result.operating_result)),
        ("Margem s/ receita total", _opt_pct(result.margin_pct_of_total_revenue)),
        ("Custo por litro vendido", _opt_money(result.cost_per_liter_sold)),
        ("Resultado por litro vendido", _opt_money(result.result_per_liter_sold)),
        ("Preço de equilíbrio do leite (R$/L)", _opt_money(result.break_even_milk_price_per_liter)),
    )
    cards_html = "".join(
        f'<div class="metric"><span>{escape(label)}</span><strong>{escape(value)}</strong></div>'
        for label, value in cards
    )

    scale_note, chart_rows = _signed_bar_rows_and_scale((
        ("Receita total", result.total_revenue),
        ("Custo total", -result.total_cost),
        ("Resultado operacional", result.operating_result),
    ))

    parts = [
        '<!doctype html><html lang="pt-BR"><head><meta charset="utf-8">',
        '<meta name="viewport" content="width=device-width,initial-scale=1">',
        '<meta name="referrer" content="no-referrer">',
        '<meta http-equiv="Content-Security-Policy" content="default-src \'none\'; style-src \'unsafe-inline\'; object-src \'none\'; base-uri \'none\'; form-action \'none\'">',
        f'<title>AgroFinBR | {escape(heading)}</title>',
        '<style>'
        ':root{color-scheme:light;--ink:#172d27;--muted:#52665a;--line:#c6d3cb;--accent:#236b45;--loss:#a33135}'
        '*{box-sizing:border-box}body{font:15px/1.5 system-ui,sans-serif;color:var(--ink);margin:24px auto;padding:0 16px;max-width:1050px}'
        'h1,h2,h3{line-height:1.2}h2{border-bottom:2px solid #396653;padding-bottom:6px;margin-top:28px}'
        '.metrics{display:flex;flex-wrap:wrap;gap:10px;margin:12px 0 18px}'
        '.metric{flex:1 1 180px;display:flex;flex-direction:column;justify-content:space-between;border:1px solid var(--line);border-radius:8px;padding:10px 12px;background:#fafcfa}'
        '.metric span{font-size:.85rem;color:var(--muted)}.metric strong{font-size:1.05rem;font-variant-numeric:tabular-nums;margin-top:4px}'
        'table{width:100%;border-collapse:collapse;margin:12px 0 20px;font-variant-numeric:tabular-nums}'
        'th,td{padding:8px;border:1px solid var(--line);text-align:right;overflow-wrap:anywhere}th:first-child,td:first-child{text-align:left}'
        'th{background:#e9f0eb}tbody tr:nth-child(even){background:#f7faf8}p{max-width:85ch}'
        '.note{border-left:3px solid var(--accent);padding-left:10px;color:var(--muted)}'
        '.scroll{overflow-x:auto}.scroll:focus-visible{outline:3px solid var(--accent);outline-offset:1px}'
        '.chart-key{display:flex;flex-wrap:wrap;align-items:center;gap:.5rem 1.25rem;margin:.75rem 0}'
        '.chart-key-item{display:inline-flex;align-items:center;gap:.5rem;font-weight:600;font-size:.9rem}'
        '.chart-sample{display:inline-block;width:36px;height:12px;border-radius:3px;flex:none;background:var(--accent)}'
        '.chart-sample.loss-sample{background:var(--loss)}'
        '.chart-sample.zero-sample{background:linear-gradient(to right,transparent calc(50% - .5px),#82958a calc(50% - .5px),#82958a calc(50% + .5px),transparent calc(50% + .5px));height:20px}'
        '.chartrow{display:grid;grid-template-columns:160px 1fr;gap:12px;align-items:center;margin:10px 0}'
        '.chartrow>*,.barcell{min-width:0;overflow-wrap:anywhere}'
        '.track{height:18px;position:relative;background:#edf3ed;border-radius:3px}'
        '.zero{position:absolute;height:100%;left:50%;border-left:1px solid #8c9c90}'
        '.bar{position:absolute;top:2px;bottom:2px;background:var(--accent);border-radius:2px}.bar.loss{background:var(--loss)}'
        '.value{font-size:.84rem;display:block;text-align:right;font-variant-numeric:tabular-nums}'
        '@media(max-width:540px){.chartrow{grid-template-columns:1fr;gap:6px}}'
        '@media print{body{margin:0;max-width:none;font-size:9.5pt}thead{display:table-header-group}tr,.metric{break-inside:avoid}h2,h3{break-after:avoid}.scroll{overflow:visible}}'
        '</style></head><body>',
        f'<header><h1>{escape(heading)}</h1>'
        '<p>AgroFinBR · orçamento determinístico por período na pecuária leiteira</p></header>',
        '<p class="note">Totais do período declarado, sem variação automática de estoques, compras de leite ou depreciação implícita.</p>',
    ]

    parts.append(f'<section><h2>1. Indicadores produtivos e econômicos</h2><div class="metrics">{cards_html}</div>')
    parts.append(
        '<div class="chart-key" id="chart-key" aria-label="Legenda do balanço do leite">'
        '<span class="chart-key-item"><span class="chart-sample" aria-hidden="true"></span>Receita / resultado positivo</span>'
        '<span class="chart-key-item"><span class="chart-sample loss-sample" aria-hidden="true"></span>Custo / resultado negativo</span>'
        '<span class="chart-key-item"><span class="chart-sample zero-sample" aria-hidden="true"></span>Zero</span>'
        '</div>'
    )
    parts.append(f'<p id="chart-scale" class="note">{escape(scale_note)}</p>')
    parts.append(
        '<div id="dairy-chart" role="group" aria-label="Comparação entre receita total, custo total e resultado operacional" aria-describedby="chart-key chart-scale">'
        + "".join(chart_rows)
        + '</div></section>'
    )

    parts.append('<section><h2>2. Produção, receitas e estrutura de custos</h2>')
    parts.append('<div class="scroll" tabindex="0" role="region" aria-label="Detalhamento produtivo e financeiro do leite">')
    parts.append(_table(
        ("Indicador", "Valor"),
        (
            ("Percentual comercializado", _opt_pct(result.marketed_pct)),
            ("Produção por vaca/dia (L)", _opt_num(result.liters_produced_per_cow_day)),
            ("Venda diária (L/dia)", _number(result.liters_sold_per_day)),
            ("Receita do leite", _money(result.milk_revenue)),
            ("Outras receitas", _money(result.other_revenue)),
            ("Custo de alimentação", _money(result.feed_cost)),
            ("Alimentação por litro vendido", _opt_money(result.feed_cost_per_liter_sold)),
            ("Outros custos variáveis", _money(result.other_cost)),
            ("Custos fixos", _money(result.fixed_cost)),
        ),
    ))
    parts.append('</div></section>')
    parts.append('<footer><p>Relatório local gerado offline pelo AgroFinBR. O preço de equilíbrio desconta outras receitas e possui piso em zero.</p></footer></body></html>')
    return "\n".join(parts)


def _metric_cards_html(cards: Sequence[tuple[str, str]]) -> str:
    return "".join(
        f'<div class="metric"><span>{escape(label)}</span><strong>{escape(value)}</strong></div>'
        for label, value in cards
    )


# Keep month labels and numeric columns intact, even when the table needs scrolling.
_MONTHLY_TABLE_CSS = (
    'h1,.metric{overflow-wrap:anywhere}'
    '.scroll td{white-space:nowrap;overflow-wrap:normal}'
    '@media screen{.scroll th{overflow-wrap:normal}'
    '.scroll :is(th,td):first-child{position:sticky;left:0}'
    '.scroll td:first-child{background:white}'
    '.scroll tr:nth-child(even) td:first-child{background:#f7faf8}}'
    '@media print{.chartrow{break-inside:avoid}'
    '.scroll :is(th,td){font-size:8.5pt;padding:4px 3px}}'
)
_RECONCILIATION_TABLE_CSS = _MONTHLY_TABLE_CSS + (
    '@page{size:A4 landscape;margin:10mm}'
    # Only identifiers and unit codes may wrap in the wide exposure calendar.
    '@media print{#exposure-events td:is(:nth-child(3),:nth-child(4),:nth-child(5))'
    '{overflow-wrap:anywhere;white-space:normal}}'
)


def _standalone_report_head(
    heading: str, subtitle: str, note: str, *, include_warn: bool = False, table_css: str = "",
) -> list[str]:
    warn_var = ";--warn:#9a5b13" if include_warn else ""
    warn_css = ".warn{border-left:4px solid var(--warn);padding:8px 12px;background:#fffaf2;color:#5c370b}" if include_warn else ""
    return [
        '<!doctype html><html lang="pt-BR"><head><meta charset="utf-8">',
        '<meta name="viewport" content="width=device-width,initial-scale=1">',
        '<meta name="referrer" content="no-referrer">',
        '<meta http-equiv="Content-Security-Policy" content="default-src \'none\'; style-src \'unsafe-inline\'; object-src \'none\'; base-uri \'none\'; form-action \'none\'">',
        f'<title>AgroFinBR | {escape(heading)}</title>',
        '<style>'
        f':root{{color-scheme:light;--ink:#172d27;--muted:#52665a;--line:#c6d3cb;--accent:#236b45;--loss:#a33135{warn_var}}}'
        '*{box-sizing:border-box}body{font:15px/1.5 system-ui,sans-serif;color:var(--ink);margin:24px auto;padding:0 16px;max-width:1050px}'
        'h1,h2,h3{line-height:1.2}h2{border-bottom:2px solid #396653;padding-bottom:6px;margin-top:28px}'
        '.metrics{display:flex;flex-wrap:wrap;gap:10px;margin:12px 0 18px}'
        '.metric{flex:1 1 180px;display:flex;flex-direction:column;justify-content:space-between;border:1px solid var(--line);border-radius:8px;padding:10px 12px;background:#fafcfa}'
        '.metric span{font-size:.85rem;color:var(--muted)}.metric strong{font-size:1.05rem;font-variant-numeric:tabular-nums;margin-top:4px}'
        'table{width:100%;border-collapse:collapse;margin:12px 0 20px;font-variant-numeric:tabular-nums}'
        'th,td{padding:8px;border:1px solid var(--line);text-align:right;overflow-wrap:anywhere}th:first-child,td:first-child{text-align:left}'
        'th{background:#e9f0eb}tbody tr:nth-child(even){background:#f7faf8}p{max-width:85ch}'
        '.note{border-left:3px solid var(--accent);padding-left:10px;color:var(--muted)}'
        + warn_css + table_css +
        '.scroll{overflow-x:auto}.scroll:focus-visible{outline:3px solid var(--accent);outline-offset:1px}'
        '.chart-key{display:flex;flex-wrap:wrap;align-items:center;gap:.5rem 1.25rem;margin:.75rem 0}'
        '.chart-key-item{display:inline-flex;align-items:center;gap:.5rem;font-weight:600;font-size:.9rem}'
        '.chart-sample{display:inline-block;width:36px;height:12px;border-radius:3px;flex:none;background:var(--accent)}'
        '.chart-sample.loss-sample{background:var(--loss)}'
        '.chart-sample.zero-sample{background:linear-gradient(to right,transparent calc(50% - .5px),#82958a calc(50% - .5px),#82958a calc(50% + .5px),transparent calc(50% + .5px));height:20px}'
        '.chartrow{display:grid;grid-template-columns:160px 1fr;gap:12px;align-items:center;margin:10px 0}'
        '.chartrow>*,.barcell{min-width:0;overflow-wrap:anywhere}'
        '.track{height:18px;position:relative;background:#edf3ed;border-radius:3px}'
        '.zero{position:absolute;height:100%;left:50%;border-left:1px solid #8c9c90}'
        '.bar{position:absolute;top:2px;bottom:2px;background:var(--accent);border-radius:2px}.bar.loss{background:var(--loss)}'
        '.value{font-size:.84rem;display:block;text-align:right;font-variant-numeric:tabular-nums}'
        '@media(max-width:540px){.chartrow{grid-template-columns:1fr;gap:6px}}'
        '@media print{body{margin:0;max-width:none;font-size:9.5pt}thead{display:table-header-group}tr,.metric{break-inside:avoid}h2,h3{break-after:avoid}.scroll{overflow:visible}}'
        '</style></head><body>',
        f'<header><h1>{escape(heading)}</h1><p>{escape(subtitle)}</p></header>',
        f'<p class="note">{escape(note)}</p>',
    ]


def _signed_chart_block(
    chart_id: str,
    key_label: str,
    pos_label: str,
    neg_label: str,
    chart_label: str,
    items: Sequence[tuple[str, Decimal]],
) -> list[str]:
    scale_note, chart_rows = _signed_bar_rows_and_scale(items)
    return [
        f'<div class="chart-key" id="chart-key" aria-label="{escape(key_label)}">'
        f'<span class="chart-key-item"><span class="chart-sample" aria-hidden="true"></span>{escape(pos_label)}</span>'
        f'<span class="chart-key-item"><span class="chart-sample loss-sample" aria-hidden="true"></span>{escape(neg_label)}</span>'
        '<span class="chart-key-item"><span class="chart-sample zero-sample" aria-hidden="true"></span>Zero</span>'
        '</div>',
        f'<p id="chart-scale" class="note">{escape(scale_note)}</p>',
        f'<div id="{escape(chart_id)}" role="group" aria-label="{escape(chart_label)}" aria-describedby="chart-key chart-scale">'
        + "".join(chart_rows)
        + '</div>',
    ]


def economics_report_html(budget: EconomicBudget, *, title: str | None = None) -> str:
    """Render a standalone printable HTML report for economic cost layers (COE, COT, CT)."""
    if not isinstance(budget, EconomicBudget):
        raise ValueError("Expected EconomicBudget.")
    heading = _validate_report_title(title, "Orçamento econômico (COE, COT e CT)")

    cards = [
        ("Receita bruta", _money(budget.revenue)),
        ("COE", _money(budget.coe)),
        ("COT", _money(budget.cot)),
        ("CT", _money(budget.ct)),
        ("Margem bruta", _money(budget.gross_margin)),
        ("Margem líquida", _money(budget.net_margin)),
        ("Lucro econômico", _money(budget.economic_profit)),
        ("Margem econômica", "Não aplicável" if budget.economic_margin_pct is None else f"{_number(budget.economic_margin_pct)}%"),
    ]
    if budget.quantity is not None:
        cards.extend((
            ("Quantidade", _number(budget.quantity)),
            ("COE unitário", "Não aplicável" if budget.coe_per_unit is None else _money(budget.coe_per_unit)),
            ("COT unitário", "Não aplicável" if budget.cot_per_unit is None else _money(budget.cot_per_unit)),
            ("CT unitário", "Não aplicável" if budget.ct_per_unit is None else _money(budget.ct_per_unit)),
        ))

    parts = _standalone_report_head(
        heading,
        "AgroFinBR · camadas de custo econômico (COE, COT e CT) em um período comum",
        "Margens econômicas não equivalem a fluxo de caixa (não modelam datas de recebimento, estoques, amortização de dívida ou tributos).",
    )
    parts.append(f'<section><h2>1. Indicadores econômicos</h2><div class="metrics">{_metric_cards_html(cards)}</div>')
    parts.extend(_signed_chart_block(
        "economics-chart",
        "Legenda do orçamento econômico",
        "Receita / margem positiva",
        "Custo / margem negativa",
        "Comparação entre receita bruta, camadas de custo e margens econômicas",
        (
            ("Receita bruta", budget.revenue),
            ("COE (-)", -budget.coe),
            ("COT (-)", -budget.cot),
            ("CT (-)", -budget.ct),
            ("Margem bruta", budget.gross_margin),
            ("Margem líquida", budget.net_margin),
            ("Lucro econômico", budget.economic_profit),
        ),
    ))
    parts.append('</section><section><h2>2. Composição de custos e resultados</h2>')
    parts.append('<div class="scroll" tabindex="0" role="region" aria-label="Detalhamento do orçamento econômico">')
    parts.append(_table(
        ("Componente", "Valor"),
        (
            ("Receita bruta", _money(budget.revenue)),
            ("Despesas operacionais", _money(budget.operating_expenses)),
            ("Despesas administrativas", _money(budget.administrative_expenses)),
            ("Juros de capital de giro", _money(budget.working_capital_interest)),
            ("Custo Operacional Efetivo (COE)", _money(budget.coe)),
            ("Depreciação econômica", _money(budget.depreciation)),
            ("Remuneração da administração / família", _money(budget.management_remuneration)),
            ("Custo Operacional Total (COT)", _money(budget.cot)),
            ("Oportunidade do capital fixo próprio", _money(budget.own_fixed_capital_opportunity)),
            ("Oportunidade do capital circulante próprio", _money(budget.own_working_capital_opportunity)),
            ("Oportunidade da terra própria", _money(budget.land_opportunity)),
            ("Custo Total (CT)", _money(budget.ct)),
            ("Margem bruta (Receita − COE)", _money(budget.gross_margin)),
            ("Margem líquida (Receita − COT)", _money(budget.net_margin)),
            ("Lucro econômico (Receita − CT)", _money(budget.economic_profit)),
        ),
    ))
    parts.append('</div></section>')
    parts.append('<footer><p>Relatório local gerado offline pelo AgroFinBR. Não infere preços de referência, tributos, crédito bancário ou parecer contábil.</p></footer></body></html>')
    return "\n".join(parts)


def partial_budget_report_html(budget: PartialBudget, *, title: str | None = None) -> str:
    """Render a standalone printable HTML report for a partial-budget incremental analysis."""
    if not isinstance(budget, PartialBudget):
        raise ValueError("Expected PartialBudget.")
    heading = _validate_report_title(title, "Orçamento parcial (análise incremental)")

    if budget.incremental_result > 0:
        situation = "Incremento positivo"
    elif budget.incremental_result < 0:
        situation = "Incremento negativo"
    else:
        situation = "Neutro (R$ 0,00)"

    cards = (
        ("Benefícios totais", _money(budget.benefits)),
        ("Ônus totais", _money(budget.burdens)),
        ("Resultado incremental", _money(budget.incremental_result)),
        ("Situação", situation),
    )
    parts = _standalone_report_head(
        heading,
        "AgroFinBR · análise incremental em base econômica comum",
        "Avalia apenas alterações incrementais de um período frente ao cenário-base; não substitui análise descontada de investimento multiperíodo.",
    )
    parts.append(f'<section><h2>1. Resumo incremental</h2><div class="metrics">{_metric_cards_html(cards)}</div>')
    parts.extend(_signed_chart_block(
        "partial-budget-chart",
        "Legenda do orçamento parcial",
        "Benefício / resultado positivo",
        "Ônus / resultado negativo",
        "Comparação entre benefícios, ônus e resultado incremental",
        (
            ("Receita adicional", budget.added_revenue),
            ("Redução de custos", budget.reduced_costs),
            ("Custos adicionais (-)", -budget.added_costs),
            ("Receita perdida (-)", -budget.lost_revenue),
            ("Resultado incremental", budget.incremental_result),
        ),
    ))
    parts.append('</section><section><h2>2. Componentes incrementais</h2>')
    parts.append('<div class="scroll" tabindex="0" role="region" aria-label="Detalhamento do orçamento parcial">')
    parts.append(_table(
        ("Componente", "Valor"),
        (
            ("Receita adicional", _money(budget.added_revenue)),
            ("Redução de custos", _money(budget.reduced_costs)),
            ("Benefícios totais", _money(budget.benefits)),
            ("Custos adicionais", _money(budget.added_costs)),
            ("Receita perdida", _money(budget.lost_revenue)),
            ("Ônus totais", _money(budget.burdens)),
            ("Resultado incremental", _money(budget.incremental_result)),
        ),
    ))
    parts.append('</div></section>')
    parts.append('<footer><p>Relatório local gerado offline pelo AgroFinBR. Mantenha moeda, período e base econômica consistentes entre os itens.</p></footer></body></html>')
    return "\n".join(parts)


def leasing_report_html(report: LandUseReport, *, title: str | None = None) -> str:
    """Render a standalone printable HTML report comparing economic land-use payments."""
    if not isinstance(report, LandUseReport):
        raise ValueError("Expected LandUseReport.")
    heading = _validate_report_title(title, "Comparação de pagamentos pelo uso da terra")

    cards = (
        ("Área (ha)", _number(report.area_ha)),
        ("Produtividade (unid./ha)", _number(report.yield_per_ha)),
        ("Preço unitário", _money(report.unit_price)),
        ("Receita bruta/ha", _money(report.revenue_per_ha)),
        ("Custo não-terra/ha", _money(report.nonland_cost_per_ha)),
        ("Meta/ha", _money(report.target_per_ha)),
        ("Disponível para terra/ha", _money(report.available_for_land_per_ha)),
        ("Pagamento máx./ha", "Não aplicável" if report.max_payment_per_ha is None else _money(report.max_payment_per_ha)),
        ("Máx. unidades/ha", "Não aplicável" if report.max_product_units_per_ha is None else _number(report.max_product_units_per_ha)),
        ("Máx. % da receita", "Não aplicável" if report.max_revenue_share_pct is None else f"{_number(report.max_revenue_share_pct)}%"),
    )

    parts = _standalone_report_head(
        heading,
        "AgroFinBR · capacidade econômica de pagamento pelo uso da terra (ótica do operador)",
        "Equivalência econômica por unidade ou percentual de receita sem compartilhamento de custos, tributação ou aconselhamento jurídico/contratual.",
    )
    parts.append(f'<section><h2>1. Capacidade econômica de pagamento</h2><div class="metrics">{_metric_cards_html(cards)}</div></section>')

    if report.offers:
        kind_labels = {
            "cash": "Fixo em R$/ha",
            "product_units": "Equivalente em produto",
            "revenue_share": "Participação na receita",
        }
        rows = []
        for row in report.offers:
            o = row.offer
            if o.kind == "cash":
                param = _money(o.amount)
            elif o.kind == "product_units":
                param = f"{_number(o.amount)} unid./ha"
            else:
                param = f"{_number(o.amount)}%"
            rows.append((
                o.code,
                kind_labels[o.kind],
                param,
                _money(row.payment_per_ha),
                _money(row.total_payment),
                _money(row.tenant_result_per_ha),
                _money(row.total_tenant_result),
                "Sim" if row.meets_target else "Não",
                "Não aplicável" if row.break_even_yield is None else _number(row.break_even_yield),
            ))
        parts.append('<section><h2>2. Comparação das propostas</h2>')
        parts.extend(_signed_chart_block(
            "leasing-chart",
            "Legenda do resultado das propostas",
            "Resultado total positivo",
            "Resultado total negativo",
            "Comparação do resultado total do operador por proposta de pagamento pela terra",
            tuple((row.offer.code, row.total_tenant_result) for row in report.offers),
        ))
        parts.append('<div class="scroll" tabindex="0" role="region" aria-label="Tabela de comparação das propostas de uso da terra">')
        parts.append(_table(
            ("Código", "Modalidade", "Parâmetro", "Pagamento/ha", "Pagamento total", "Resultado/ha", "Resultado total", "Atende meta", "Prod. equilíbrio (unid./ha)"),
            rows,
        ))
        parts.append('</div></section>')
    else:
        parts.append(
            '<section><h2>2. Propostas avaliadas</h2>'
            '<p class="note">Nenhuma proposta de pagamento foi informada para comparação. Nenhum gráfico ou tabela de propostas foi gerado.</p></section>'
        )

    parts.append('<footer><p>Relatório local gerado offline pelo AgroFinBR. Não constitui minuta contratual, recomendação jurídica ou referência de mercado fundiário.</p></footer></body></html>')
    return "\n".join(parts)


def planning_report_html(plan: FarmPlan, *, title: str | None = None) -> str:
    """Render a standalone printable HTML report for a certified linear farm plan."""
    if not isinstance(plan, FarmPlan):
        raise ValueError("Expected FarmPlan.")
    if plan.status not in ("optimal", "infeasible_minimum"):
        raise ValueError("Unsupported FarmPlan status.")
    heading = _validate_report_title(title, "Planejamento linear de alocação de recursos")

    parts = _standalone_report_head(
        heading,
        "AgroFinBR · programação linear exata com certificado primal/dual",
        "Modelo contínuo com coeficientes não negativos e limites finitos por atividade; não contempla restrições inteiras, rotação agronômica ou variação de preços.",
        include_warn=plan.status == "infeasible_minimum",
    )

    if plan.status == "optimal":
        cards = (
            ("Status", "Ótimo certificado"),
            ("Contribuição ótima", "Não aplicável" if plan.objective_value is None else _money(plan.objective_value)),
            ("Limite superior certificado", "Não aplicável" if plan.certified_upper_bound is None else _money(plan.certified_upper_bound)),
            ("Atividades alocadas", str(len(plan.allocations))),
            ("Recursos avaliados", str(len(plan.resources))),
            ("Pivôs simplex", str(plan.pivots)),
        )
        parts.append(f'<section><h2>1. Solução certificada</h2><div class="metrics">{_metric_cards_html(cards)}</div>')
        parts.extend(_signed_chart_block(
            "planning-chart",
            "Legenda da contribuição por atividade",
            "Contribuição positiva",
            "Contribuição negativa",
            "Contribuição econômica por atividade na alocação ótima",
            tuple((a.code, _as_decimal(a.contribution)) for a in plan.allocations),
        ))
        parts.append('</section><section><h2>2. Alocação ótima por atividade</h2>')
        parts.append('<div class="scroll" tabindex="0" role="region" aria-label="Tabela de alocação por atividade">')
        parts.append(_table(
            ("Atividade", "Alocado", "Mínimo", "Máximo", "Contribuição", "Dual limite sup."),
            tuple(
                (
                    a.code,
                    _number(a.units),
                    _number(a.minimum_units),
                    _number(a.maximum_units),
                    _money(a.contribution),
                    _money(a.upper_bound_dual),
                )
                for a in plan.allocations
            ),
        ))
        parts.append('</div></section><section><h2>3. Uso de recursos e valores-sombra</h2>')
        parts.append('<div class="scroll" tabindex="0" role="region" aria-label="Tabela de uso de recursos e valores-sombra">')
        parts.append(_table(
            ("Recurso", "Capacidade", "Utilizado", "Sobra", "Valor-sombra"),
            tuple(
                (
                    r.code,
                    _number(r.capacity),
                    _number(r.used),
                    _number(r.remaining),
                    _money(r.shadow_value),
                )
                for r in plan.resources
            ),
        ))
        parts.append('</div></section>')
    else:
        cards = (
            ("Status", "Inviável nos mínimos"),
            ("Recursos com déficit", str(len(plan.shortfalls))),
            ("Pivôs simplex", str(plan.pivots)),
        )
        parts.append(f'<section><h2>1. Diagnóstico de inviabilidade</h2><div class="metrics">{_metric_cards_html(cards)}</div>')
        parts.append('<p class="warn">Plano inviável nos mínimos declarados: os compromissos mínimos das atividades excedem a capacidade disponível de um ou mais recursos.</p></section>')
        parts.append('<section><h2>2. Déficits de capacidade nos mínimos</h2>')
        parts.append('<div class="scroll" tabindex="0" role="region" aria-label="Tabela de déficits nos mínimos declarados">')
        parts.append(_table(
            ("Recurso", "Capacidade", "Exigido no mínimo", "Déficit"),
            tuple(
                (
                    s.code,
                    _number(s.capacity),
                    _number(s.required_at_minimum),
                    _number(s.shortfall),
                )
                for s in plan.shortfalls
            ),
        ))
        parts.append('</div></section>')

    parts.append('<footer><p>Relatório local gerado offline pelo AgroFinBR. Revise limites mínimos/máximos, unidade dos coeficientes e premissas agronômicas.</p></footer></body></html>')
    return "\n".join(parts)


def seasonal_credit_report_html(credit: SeasonalCredit, *, title: str | None = None) -> str:
    """Render a standalone printable HTML report for a seasonal rural credit schedule."""
    if not isinstance(credit, SeasonalCredit):
        raise ValueError("Expected SeasonalCredit.")
    heading = _validate_report_title(title, "Cronograma de crédito rural sazonal")
    grace_label = (
        "Juros acumulados na 1ª parcela"
        if credit.grace_interest == "at_first_payment"
        else "Juros mensais na carência"
    )
    cards = (
        ("Principal financiado", _money(credit.principal)),
        ("Taxa efetiva anual", f"{_number(credit.annual_effective_rate_pct)}%"),
        ("1ª amortização", f"Mês {credit.first_principal_month}"),
        ("Periodicidade", f"{credit.interval_months} mês(es)"),
        ("Parcelas de principal", str(credit.principal_installments)),
        ("Juros na carência", grace_label),
        ("Total de juros", _money(credit.total_interest)),
        ("Total pago", _money(credit.total_paid)),
    )

    parts = _standalone_report_head(
        heading,
        "AgroFinBR · cronograma ilustrativo de amortização sazonal a taxa fixa",
        "Valores antes do arredondamento contratual a centavos; não inclui IOF, tarifas, seguros, rebates ou elegibilidade oficial.",
    )
    parts.append(f'<section><h2>1. Condições e resumo do financiamento</h2><div class="metrics">{_metric_cards_html(cards)}</div>')
    parts.extend(_signed_chart_block(
        "seasonal-credit-chart",
        "Legenda dos totais do financiamento",
        "Principal / juros / total",
        "Valor negativo",
        "Comparação entre principal financiado, juros totais e total pago",
        (
            ("Principal", credit.principal),
            ("Total de juros", credit.total_interest),
            ("Total pago", credit.total_paid),
        ),
    ))
    parts.append('</section><section><h2>2. Cronograma de pagamentos</h2>')
    parts.append('<div class="scroll" tabindex="0" role="region" aria-label="Tabela de pagamentos do crédito sazonal">')
    parts.append(_table(
        ("Mês", "Meses decorridos", "Saldo inicial", "Juros", "Amortização", "Parcela", "Saldo final"),
        tuple(
            (
                str(r.month),
                str(r.months_since_previous_payment),
                _money(r.opening_principal),
                _money(r.interest),
                _money(r.amortization),
                _money(r.payment),
                _money(r.closing_principal),
            )
            for r in credit.payments
        ),
    ))
    parts.append('</div></section>')
    parts.append('<footer><p>Relatório local gerado offline pelo AgroFinBR. Não substitui CET, contrato bancário ou simulação de fluxo de caixa completo.</p></footer></body></html>')
    return "\n".join(parts)


def insurance_report_html(scenario: InsuranceScenario, *, title: str | None = None) -> str:
    """Render a standalone printable HTML report for a yield insurance simulation."""
    if not isinstance(scenario, InsuranceScenario):
        raise TypeError("Expected InsuranceScenario.")
    heading = _validate_report_title(title, "Relatório de seguro de produtividade")
    coverage_label = {True: "Sim", False: "Não", None: "Não informado"}[scenario.covered_event]
    cards = (
        ("Produtividade garantida", f"{_number(scenario.guaranteed_yield)} un/ha"),
        ("Déficit de produtividade", f"{_number(scenario.yield_shortfall)} un/ha"),
        ("Indenização hipotética", _money(scenario.indemnity)),
        ("Prêmio do produtor", _money(scenario.producer_premium)),
        ("Resultado sem seguro", _money(scenario.unprotected_result)),
        ("Resultado com seguro", _money(scenario.protected_result)),
        ("Efeito líquido do seguro", _money(scenario.incremental_result)),
    )
    parts = _standalone_report_head(
        heading,
        "AgroFinBR · simulação hipotética de cobertura de produtividade",
        "Modelo ilustrativo baseado nas premissas informadas; não é cotação de seguradora, apólice vigente ou garantia de elegibilidade.",
    )
    parts.append(f'<section><h2>1. Resultado com e sem seguro</h2><div class="metrics">{_metric_cards_html(cards)}</div>')
    parts.extend(_signed_chart_block(
        "insurance-chart",
        "Legenda dos resultados do seguro",
        "Resultado positivo / ganho líquido",
        "Prejuízo / impacto negativo",
        "Comparação entre resultado sem seguro, resultado com seguro e efeito líquido",
        (
            ("Resultado sem seguro", scenario.unprotected_result),
            ("Resultado com seguro", scenario.protected_result),
            ("Efeito líquido", scenario.incremental_result),
        ),
    ))
    parts.append('</section><section><h2>2. Detalhamento do sinistro simulado</h2>')
    parts.append('<div class="scroll" tabindex="0" role="region" aria-label="Detalhamento da simulação de seguro">')
    parts.append(_table(
        ("Indicador", "Valor"),
        (
            ("Evento coberto na simulação", coverage_label),
            ("Produtividade garantida", f"{_number(scenario.guaranteed_yield)} un/ha"),
            ("Déficit abaixo da garantia", f"{_number(scenario.yield_shortfall)} un/ha"),
            ("Indenização bruta (antes de franquia/teto)", _money(scenario.gross_indemnity)),
            ("Indenização líquida hipotética", _money(scenario.indemnity)),
            ("Prêmio pago pelo produtor", _money(scenario.producer_premium)),
            ("Resultado sem seguro", _money(scenario.unprotected_result)),
            ("Resultado com seguro", _money(scenario.protected_result)),
            ("Efeito líquido (indenização − prêmio)", _money(scenario.incremental_result)),
        ),
    ))
    parts.append('</div></section>')
    parts.append('<footer><p>Relatório local gerado offline pelo AgroFinBR. Confira condições reais da apólice, vistoria e subvenção.</p></footer></body></html>')
    return "\n".join(parts)


def feed_budget_report_html(budget: FeedBudget, *, title: str | None = None) -> str:
    """Render a standalone printable HTML report for a livestock feed budget."""
    if not isinstance(budget, FeedBudget):
        raise TypeError("Expected FeedBudget.")
    heading = _validate_report_title(title, "Relatório de custo de alimentação")
    cp_pct_label = "Não aplicável" if budget.crude_protein_pct_dm is None else f"{_number(budget.crude_protein_pct_dm)}%"
    unit_cost_label = "Não aplicável" if budget.feed_cost_per_output_unit is None else _money(budget.feed_cost_per_output_unit)
    cards = (
        ("Custo total de alimentação", _money(budget.total_feed_cost)),
        ("Custo por cabeça/dia", _money(budget.cost_per_head_day)),
        ("Custo por unidade produzida", unit_cost_label),
        ("Consumo natural", f"{_number(budget.consumed_as_fed_kg_per_head_day)} kg/cab/dia"),
        ("Compra natural", f"{_number(budget.purchased_as_fed_kg_per_head_day)} kg/cab/dia"),
        ("Matéria seca", f"{_number(budget.dry_matter_kg_per_head_day)} kg/cab/dia"),
        ("Proteína bruta (% MS)", cp_pct_label),
    )
    parts = _standalone_report_head(
        heading,
        "AgroFinBR · orçamento físico e financeiro de dieta informada",
        "Cálculo contábil de dieta definida por profissional; não formula rações nem estima exigências nutricionais ou desempenho animal.",
    )
    parts.append(f'<section><h2>1. Resumo do período ({escape(_number(budget.animal_days))} animal-dias)</h2><div class="metrics">{_metric_cards_html(cards)}</div></section>')
    parts.append('<section><h2>2. Composição por ingrediente</h2>')
    parts.append('<div class="scroll" tabindex="0" role="region" aria-label="Composição da dieta por ingrediente">')
    rows = tuple(
        (
            f"Ingrediente {i}",
            f"{_number(line.purchased_kg_per_head_day)} kg",
            f"{_number(line.dry_matter_kg_per_head_day)} kg",
            f"{_number(line.crude_protein_kg_per_head_day)} kg",
            _money(line.cost_per_head_day),
        )
        for i, line in enumerate(budget.lines, start=1)
    ) + (
        (
            "Total por cabeça/dia",
            f"{_number(budget.purchased_as_fed_kg_per_head_day)} kg",
            f"{_number(budget.dry_matter_kg_per_head_day)} kg",
            f"{_number(budget.crude_protein_kg_per_head_day)} kg",
            _money(budget.cost_per_head_day),
        ),
    )
    parts.append(_table(("Item", "Compra/cab/dia", "MS/cab/dia", "PB/cab/dia", "Custo/cab/dia"), rows))
    parts.append('</div></section>')
    parts.append('<footer><p>Relatório local gerado offline pelo AgroFinBR. Compra total no período: ' + escape(_number(budget.total_purchased_kg)) + ' kg naturais.</p></footer></body></html>')
    return "\n".join(parts)


def price_protection_report_html(protection: PriceProtection, *, title: str | None = None) -> str:
    """Render a standalone printable HTML report comparing physical, futures, and put protection."""
    if not isinstance(protection, PriceProtection):
        raise TypeError("Expected PriceProtection.")
    heading = _validate_report_title(title, "Relatório de proteção de preço")
    cards = (
        ("Resultado físico sem proteção", _money(protection.physical_result)),
        ("Resultado com futuro vendido", _money(protection.futures_result)),
        ("Resultado com opção put", _money(protection.put_result)),
        ("Ajuste líquido do futuro", _money(protection.futures_net_adjustment)),
        ("Resultado líquido da put", _money(protection.put_net_payoff)),
        ("Base final (físico − futuro)", f"{_money(protection.final_basis)}/un"),
        ("Quantidade protegida", f"{_number(protection.protected_quantity)} un"),
    )
    parts = _standalone_report_head(
        heading,
        "AgroFinBR · comparação ilustrativa no vencimento (físico, futuro e opção de venda)",
        "Não simula chamadas de margem, ajustes diários, tamanho de contrato, corretagem real ou tributos; não recomenda operações.",
        include_warn=True,
    )
    parts.append(f'<section><h2>1. Comparação das alternativas no vencimento</h2><div class="metrics">{_metric_cards_html(cards)}</div>')
    if protection.exceeds_actual_sales:
        parts.append('<p class="warn">Atenção: a quantidade protegida excede a quantidade física vendida; a parcela excedente atua como posição especulativa e amplia a variabilidade do resultado.</p>')
    parts.extend(_signed_chart_block(
        "price-protection-chart",
        "Legenda dos resultados por alternativa",
        "Resultado positivo",
        "Prejuízo",
        "Comparação entre físico sem proteção, futuro vendido e opção put comprada",
        (
            ("Físico sem proteção", protection.physical_result),
            ("Com futuro vendido", protection.futures_result),
            ("Com opção put", protection.put_result),
        ),
    ))
    parts.append('</section><section><h2>2. Indicadores detalhados</h2>')
    parts.append('<div class="scroll" tabindex="0" role="region" aria-label="Indicadores da simulação de proteção de preço">')
    parts.append(_table(
        ("Indicador", "Valor"),
        (
            ("Resultado físico sem proteção", _money(protection.physical_result)),
            ("Ajuste líquido do futuro vendido", _money(protection.futures_net_adjustment)),
            ("Resultado com futuro vendido", _money(protection.futures_result)),
            ("Resultado líquido da put comprada", _money(protection.put_net_payoff)),
            ("Resultado com opção put", _money(protection.put_result)),
            ("Quantidade protegida", f"{_number(protection.protected_quantity)} un"),
            ("Proteção excede venda física?", "Sim" if protection.exceeds_actual_sales else "Não"),
            ("Base final (físico − futuro)", f"{_money(protection.final_basis)}/un"),
        ),
    ))
    parts.append('</div></section>')
    parts.append('<footer><p>Relatório local gerado offline pelo AgroFinBR. O resultado no vencimento não garante liquidez durante a vigência do contrato.</p></footer></body></html>')
    return "\n".join(parts)


def reconciliation_report_html(scenario: Reconciliation, *, title: str | None = None) -> str:
    """Render a standalone printable HTML report for a sales and futures reconciliation."""
    if not isinstance(scenario, Reconciliation):
        raise TypeError("Expected Reconciliation.")
    _period(scenario.start)
    for series in (
        scenario.original.rows,
        scenario.without_futures.rows,
        scenario.reconciled.rows,
        scenario.fixed,
        scenario.spot,
        scenario.adjustments,
        scenario.internal,
        scenario.removed_sales,
    ):
        if len(series) != 12:
            raise ValueError("Expected 12-month reconciliation series.")
    heading = _validate_report_title(title, "Relatório de conciliação de vendas e futuros")
    has_calendar = (
        len(scenario.gains) == 12
        and len(scenario.losses) == 12
        and not (not scenario.events and any(scenario.removed_sales))
    )
    with localcontext() as ctx:
        ctx.prec = 40
        offset = _index(scenario.start) - 1
        months = tuple(
            f"{year:04d}-{month + 1:02d}"
            for year, month in (divmod(offset + i, 12) for i in range(12))
        )
        total_adjustments = sum(scenario.adjustments, Decimal(0))
        total_internal = sum(scenario.internal, Decimal(0))
        max_extra_delta = Decimal(0)
        max_extra_month = None
        for i in range(12):
            delta = (
                scenario.reconciled.rows[i].reserve_shortfall
                - scenario.without_futures.rows[i].reserve_shortfall
            )
            if delta > max_extra_delta:
                max_extra_delta = delta
                max_extra_month = months[i]
        chart_items = tuple(
            (months[i], scenario.reconciled.rows[i].closing_cash)
            for i in range(12)
        )

    cards = (
        ("Período inicial", scenario.start),
        ("Caixa final (base original)", _money(scenario.original.closing_cash)),
        ("Caixa final (sem futuros)", _money(scenario.without_futures.closing_cash)),
        ("Caixa final (com futuros)", _money(scenario.reconciled.closing_cash)),
        ("Falta máxima p/ reserva (sem futuros)", _money(scenario.without_futures.maximum_reserve_shortfall)),
        ("Falta máxima p/ reserva (com futuros)", _money(scenario.reconciled.maximum_reserve_shortfall)),
        ("Ajuste líquido de futuros", _money(total_adjustments)),
        ("Repasses internos eliminados", _money(total_internal)),
        (
            "Maior aumento da falta (futuros)",
            f"{max_extra_month} (+{_money(max_extra_delta)})" if max_extra_month else "Nenhum",
        ),
    )
    parts = _standalone_report_head(
        heading,
        "AgroFinBR · conciliação local de vendas físicas, repasses internos e futuros vendidos",
        "Cenário recalculado a partir de premissas declaradas; não comprova posição aberta em bolsa, liquidação efetiva, contrato comercial ou aprovação de crédito.",
        include_warn=True,
        table_css=_RECONCILIATION_TABLE_CSS,
    )
    parts.append(f'<section><h2>1. Resumo executivo</h2><div class="metrics">{_metric_cards_html(cards)}</div>')
    if max_extra_month is not None:
        parts.append(
            f'<p class="warn">Atenção: em {escape(max_extra_month)}, os ajustes dos contratos futuros ampliam em {_money(max_extra_delta)} a falta para manter a reserva mínima em comparação ao cenário sem futuros.</p>'
        )
    parts.extend(_signed_chart_block(
        "reconciliation-chart",
        "Legenda do saldo final mensal com futuros",
        "Saldo positivo",
        "Saldo negativo",
        "Saldo final mensal de caixa conciliado com futuros (12 meses)",
        chart_items,
    ))
    parts.append('</section><section><h2>2. Fluxo mensal conciliado (12 meses)</h2>')
    parts.append('<div class="scroll" tabindex="0" role="region" aria-label="Fluxo mensal conciliado">')
    if has_calendar:
        monthly_headers = (
            "Mês", "Fixado", "Livre", "Vendas removidas", "Repasses internos",
            "Ganhos futuros", "Perdas futuros", "Ajuste líquido",
            "Saldo sem futuros", "Saldo com futuros", "Falta p/ reserva",
        )
        monthly_rows = tuple(
            (
                months[i],
                _money(scenario.fixed[i]),
                _money(scenario.spot[i]),
                _money(scenario.removed_sales[i]),
                _money(scenario.internal[i]),
                _money(scenario.gains[i]),
                _money(scenario.losses[i]),
                _money(scenario.adjustments[i]),
                _money(scenario.without_futures.rows[i].closing_cash),
                _money(scenario.reconciled.rows[i].closing_cash),
                _money(scenario.reconciled.rows[i].reserve_shortfall),
            )
            for i in range(12)
        )
    else:
        monthly_headers = (
            "Mês", "Fixado", "Livre", "Vendas removidas", "Repasses internos",
            "Ajuste líquido", "Saldo sem futuros", "Saldo com futuros", "Falta p/ reserva",
        )
        monthly_rows = tuple(
            (
                months[i],
                _money(scenario.fixed[i]),
                _money(scenario.spot[i]),
                _money(scenario.removed_sales[i]),
                _money(scenario.internal[i]),
                _money(scenario.adjustments[i]),
                _money(scenario.without_futures.rows[i].closing_cash),
                _money(scenario.reconciled.rows[i].closing_cash),
                _money(scenario.reconciled.rows[i].reserve_shortfall),
            )
            for i in range(12)
        )
    parts.append(_table(monthly_headers, monthly_rows))
    parts.append('</div></section><section><h2>3. Calendário de exposição por lote</h2>')
    if not has_calendar:
        parts.append(
            '<p class="warn">Calendário detalhado de exposição e ajustes brutos indisponíveis neste resumo herdado. Recalcule a planilha original com reconcile() para gerar os eventos por lote.</p>'
        )
    elif not scenario.events:
        parts.append(
            '<p class="note">Nenhum evento de venda física ou futuro registrado; apenas eliminações de repasses internos foram conciliadas neste período.</p>'
        )
    else:
        parts.append(
            '<p class="note">O vínculo do lote não comprova posição aberta em bolsa. O mês de liquidação indica a data assumida de caixa, não o vencimento oficial do contrato.</p>'
        )
        parts.append('<div class="scroll" id="exposure-events" tabindex="0" role="region" aria-label="Calendário de exposição por lote">')
        event_rows = tuple(
            (
                ev.month,
                ev.kind,
                ev.activity,
                ev.lot,
                ev.unit,
                "—" if ev.volume is None else _number(ev.volume),
                "—" if ev.covered is None else _number(ev.covered),
                "—" if ev.uncovered is None else _number(ev.uncovered),
                "—" if ev.contract is None else ev.contract,
                "—" if ev.contracts is None else str(ev.contracts),
                "—" if ev.receipt is None else ev.receipt,
                "—" if ev.settlement is None else ev.settlement,
                _money(ev.amount),
            )
            for ev in scenario.events
        )
        parts.append(_table(
            (
                "Mês", "Evento", "Atividade", "Lote", "Unidade",
                "Volume físico", "Com futuro", "Sem futuro",
                "Contrato", "Contratos", "Receb. livre", "Liquidação", "Valor (R$)",
            ),
            event_rows,
        ))
        parts.append('</div>')
    parts.append('</section>')
    parts.append('<footer><p>Relatório local gerado offline pelo AgroFinBR. Valores em BRL com duas casas decimais na apresentação (meio centavo afastado de zero). Todos os cálculos permanecem no dispositivo.</p></footer></body></html>')
    return "\n".join(parts)


def _credit_change(current: Decimal, previous: Decimal | None) -> str:
    """Previous level, nominal difference and relative change in BRL millions."""
    if previous is None:
        return "Sem base anterior no período disponível."
    prior = _as_decimal(previous)
    if not prior.is_finite() or prior < 0:
        raise ValueError("Expected a finite, non-negative comparison value.")
    delta = current - prior
    sign = "+" if delta > 0 else ""
    if prior:
        # Compute hundredths of a percentage point before formatting.
        points = Fraction(delta) * 100 / Fraction(prior)
        pct = _number(points)
        change = ("+" if delta > 0 and pct != "0,00" else "") + pct + "%"
    else:
        change = "sem percentual com base zero"
    return f"{_money(prior)} mi no período anterior. Diferença de {sign}{_money(delta)} mi ({change})."


def rural_credit_report_html(
    report: RuralCreditYear | RuralCreditCropYear | RuralCreditWindow,
    *,
    title: str | None = None,
) -> str:
    """Render a printable report for directed rural credit to individuals (BCB/SGS)."""
    if not isinstance(report, (RuralCreditYear, RuralCreditCropYear, RuralCreditWindow)):
        raise TypeError("Expected RuralCreditYear, RuralCreditCropYear or RuralCreditWindow.")
    if len(report.months) != 12:
        raise ValueError("Expected 12 monthly rural credit observations.")
    origin = "Dados consultados no Banco Central do Brasil."
    if isinstance(report, RuralCreditWindow):
        dates = _window_dates(report.end_year, report.end_month)
        expected = dates[12:]
        period_label = f"{expected[0]:%m/%Y} a {expected[-1]:%m/%Y}"
        window_label = "12 meses móveis"
        end_balance_label = f"Saldo em {expected[-1]:%m/%Y} (estoque, SGS 20609)"
        end_balance = report.closing_balance_brl_million
        default_title = f"Crédito rural PF — {period_label}"
        if report.source == "csv":
            origin = "Dados de CSV local. Confira a data da extração e possíveis revisões no BCB. O arquivo não foi autenticado."
        elif report.source != "sgs":
            origin = "Valores informados pelo usuário, sem verificação no BCB."
    else:
        crop = isinstance(report, RuralCreditCropYear)
        year = report.start_year if crop else report.year
        if type(year) is not int or not 1 <= year <= 9999:
            raise ValueError("Invalid rural credit year.")
        if crop and (type(report.end_year) is not int or report.end_year != year + 1):
            raise ValueError("Expected consecutive July-June years.")
        expected = tuple(date(year + i // 12, i % 12 + 1, 1) for i in (range(6, 18) if crop else range(12)))
        period_label = f"{year}/{report.end_year}" if crop else str(year)
        window_label = "Julho a junho" if crop else "Janeiro a dezembro (ano civil)"
        end_balance_label = "Saldo em " + ("junho" if crop else "dezembro") + " (estoque, SGS 20609)"
        end_balance = report.june_balance_brl_million if crop else report.year_end_balance_brl_million
        default_title = "Crédito rural PF — " + ("período " if crop else "") + period_label
    for row, month in zip(report.months, expected, strict=True):
        if not isinstance(row, RuralCreditMonth) or row.month != month:
            raise ValueError("Expected the twelve consecutive months of the stated credit period.")
    heading = _validate_report_title(title, default_title)

    def _brl_million(value) -> str:
        return f"{_money(value)} mi"

    with localcontext() as ctx:
        ctx.prec = 40
        ctx.rounding = ROUND_HALF_UP
        orig_values = [_as_decimal(m.originations_brl_million) for m in report.months]
        bal_values = [_as_decimal(m.balance_brl_million) for m in report.months]
        total_orig = _as_decimal(report.total_originations_brl_million)
        end_bal_dec = _as_decimal(end_balance)
        for val in (*orig_values, *bal_values, total_orig, end_bal_dec):
            if not val.is_finite() or val < 0:
                raise ValueError("Expected finite, non-negative credit values.")
        if total_orig != sum(orig_values, Decimal(0)) or end_bal_dec != bal_values[-1]:
            raise ValueError("Credit total or closing balance disagrees with the monthly series.")
        max_orig = max(orig_values, default=Decimal(0))
        min_orig = min(orig_values, default=Decimal(0))
        avg_orig = total_orig / Decimal(12)
        if isinstance(report, RuralCreditWindow):
            comparisons = (
                (f"Concessões frente a {dates[0]:%m/%Y} a {dates[11]:%m/%Y}",
                 _credit_change(total_orig, report.previous_originations_brl_million)),
                (f"Saldo frente a {dates[11]:%m/%Y}",
                 _credit_change(end_bal_dec, report.previous_balance_brl_million)),
            )
        else:
            delta = end_bal_dec - bal_values[0]
            comparisons = (("Variação do saldo (1º ao último mês)", ("+" if delta > 0 else "") + _brl_million(delta)),)
        if max_orig == 0:
            scale_note = "Todas as concessões mensais são R$ 0,00 mi."
        else:
            scale_note = f"Escala comum: R$ 0,00 mi a {_brl_million(max_orig)} (milhões de reais nominais)."
        chart_rows = []
        for m, val in zip(report.months, orig_values, strict=True):
            width = float(val / max_orig * 100) if max_orig > 0 else 0.0
            chart_rows.append(
                f'<div class="chartrow"><span>{escape(m.month.isoformat()[:7])}</span>'
                '<div class="barcell">'
                '<div class="track" aria-hidden="true">'
                f'<div class="bar" style="left:0%;width:{width:.6f}%"></div></div>'
                f'<span class="value">{escape(_brl_million(val))}</span>'
                '</div></div>'
            )

        # Divide and format shares under the same precision as the period summary.
        rows = tuple(
            (
                m.month.isoformat()[:7],
                _brl_million(orig),
                _percent(orig / total_orig) if total_orig > 0 else "—",
                _brl_million(bal),
            )
            for m, orig, bal in zip(report.months, orig_values, bal_values, strict=True)
        )

    cards = (
        ("Período", period_label),
        ("Janela", window_label),
        ("Total de concessões (SGS 20701)", _brl_million(total_orig)),
        ("Média mensal de concessões", _brl_million(avg_orig)),
        ("Maior / menor mês (concessões)", f"{_brl_million(max_orig)} / {_brl_million(min_orig)}"),
        (end_balance_label, _brl_million(end_bal_dec)),
        *comparisons,
    )
    parts = _standalone_report_head(
        heading,
        "AgroFinBR · crédito rural direcionado a pessoas físicas (BCB/SGS)",
        origin + " Valores em milhões de reais nominais (R$ mi), sem correção pela inflação. Séries do Banco Central do Brasil — SGS 20701 (concessões, fluxo) e SGS 20609 (saldo da carteira, estoque), sob licença ODbL 1.0. Não identifica contratos do Plano Safra nem representa taxa de juros ou elegibilidade individual.",
        table_css=_MONTHLY_TABLE_CSS,
    )
    parts.append(f'<section><h2>1. Resumo do período</h2><div class="metrics">{_metric_cards_html(cards)}</div>')
    parts.append(
        '<p class="note">Atenção metodológica: concessões (SGS 20701) são fluxos e podem ser somadas no período; o saldo da carteira (SGS 20609) é um estoque na data de encerramento e nunca deve ser somado entre meses.</p>'
    )
    parts.append(
        '<div class="chart-key" id="chart-key" aria-label="Legenda das concessões mensais">'
        '<span class="chart-key-item"><span class="chart-sample" aria-hidden="true"></span>Concessões mensais (R$ mi)</span>'
        '</div>'
    )
    parts.append(f'<p id="chart-scale" class="note">{escape(scale_note)}</p>')
    parts.append(
        '<div id="rural-credit-chart" role="group" aria-label="Concessões mensais de crédito rural PF (SGS 20701)" aria-describedby="chart-key chart-scale">'
        + "".join(chart_rows)
        + '</div></section>'
    )
    parts.append('<section><h2>2. Série mensal observada (12 meses)</h2>')
    parts.append('<div class="scroll" tabindex="0" role="region" aria-label="Série mensal de crédito rural PF">')
    parts.append(_table(
        ("Mês", "Concessões — SGS 20701 (R$ mi)", "Participação no total (%)", "Saldo da carteira — SGS 20609 (R$ mi)"),
        rows,
    ))
    parts.append('</div></section>')
    parts.append('<footer><p>Relatório local gerado pelo AgroFinBR. Referência do Banco Central do Brasil (SGS 20701 e 20609, ODbL 1.0). Valores em milhões de reais nominais (R$ mi) com duas casas decimais na apresentação (meio centavo afastado de zero).</p></footer></body></html>')
    return "\n".join(parts)
