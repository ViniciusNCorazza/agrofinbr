"""Deterministic farm-budget sensitivity analysis and portable HTML reports.

Illustrative shocks are not forecasts, probabilities or investment advice.
All scenario inputs are explicit relative percentage changes from one base.
"""
from dataclasses import dataclass
from decimal import Decimal, localcontext
from html import escape
from typing import Iterable

from .finance import FarmBudget, _d, _nonnegative, farm_budget


@dataclass(frozen=True)
class Scenario:
    name: str
    quantity_change_pct: Decimal = Decimal(0)
    price_change_pct: Decimal = Decimal(0)
    variable_cost_change_pct: Decimal = Decimal(0)
    fixed_cost_change_pct: Decimal = Decimal(0)


@dataclass(frozen=True)
class ScenarioResult:
    scenario: Scenario
    quantity: Decimal
    price: Decimal
    variable_cost_per_unit: Decimal
    fixed_cost: Decimal
    budget: FarmBudget
    change_from_base: Decimal


DEFAULT_SCENARIOS = (
    Scenario("Preço menor", price_change_pct=Decimal(-15)),
    Scenario("Custos maiores", variable_cost_change_pct=Decimal(15)),
    Scenario("Choque combinado", Decimal(-20), Decimal(-15), Decimal(15), Decimal(5)),
    Scenario("Cenário favorável", Decimal(10), Decimal(10), Decimal(-5)),
)


def stress_test(quantity, price, variable_cost_per_unit, fixed_cost,
                scenarios: Iterable[Scenario] = DEFAULT_SCENARIOS) -> tuple[ScenarioResult, ...]:
    """Evaluate independent shocks relative to the same base inputs.

    Includes the baseline as the first row. A change of -100% is allowed;
    changes below -100%, nonfinite values and duplicate names are rejected.
    The caller defines one consistent unit of quantity and one currency.
    """
    base = _nonnegative(quantity, price, variable_cost_per_unit, fixed_cost)
    with localcontext() as ctx:
        ctx.prec = 40
        base_budget = farm_budget(*base)
        results = [ScenarioResult(Scenario("Base"), *base, base_budget, Decimal(0))]
        names = {"base"}
        for s in scenarios:
            if not isinstance(s, Scenario):
                raise TypeError("Each scenario must be a Scenario.")
            if not isinstance(s.name, str) or not s.name.strip():
                raise ValueError("Scenario names must be nonempty text.")
            name = s.name.strip()
            if name.casefold() in names:
                raise ValueError("Duplicate scenario name.")
            names.add(name.casefold())
            shocks = tuple(_d(value) for value in (s.quantity_change_pct, s.price_change_pct,
                           s.variable_cost_change_pct, s.fixed_cost_change_pct))
            if any(x < -100 for x in shocks):
                raise ValueError("Scenario changes cannot be less than -100%.")
            normalized = Scenario(name, *shocks)
            inputs = tuple(x * (1 + pct / 100) for x, pct in zip(base, shocks))
            budget = farm_budget(*inputs)
            results.append(ScenarioResult(normalized, *inputs, budget,
                           budget.operating_result - base_budget.operating_result))
        return tuple(results)


def _display(value: Decimal | None) -> str:
    if value is None:
        return "—"
    if value == 0:
        value = Decimal(0)
    out = format(value, ",.2f").replace(",", "_").replace(".", ",").replace("_", ".")
    return "0,00" if out == "-0,00" else out


def scenario_html(rows: Iterable[ScenarioResult]) -> str:
    """Self-contained accessible report. No network requests, JS, or tracking.

    The chart shows the operating result using a common zero-centered scale.
    All names are HTML-escaped; report data is whatever the caller supplies.
    """
    rows = tuple(rows)
    if not rows:
        raise ValueError("At least one scenario is required.")
    scale = max((abs(r.budget.operating_result) for r in rows), default=Decimal(0)) or Decimal(1)
    all_zero = all(r.budget.operating_result == 0 for r in rows)
    scale_label = _display(scale)
    scale_note = f"Escala comum: -R$ {scale_label} a R$ {scale_label}; zero no centro."
    if all_zero:
        scale_note += " Todos os resultados são zero."
    table = []
    bars = []
    for r in rows:
        label = escape(r.scenario.name)
        result = r.budget.operating_result
        width = float(abs(result) / scale * 50)
        left = 50 - width if result < 0 else 50
        color = "loss" if result < 0 else "gain"
        bars.append(f'<div class="chartrow"><span>{label}</span><div class="track" aria-hidden="true"><div class="zero"></div><div class="bar {color}" style="left:{left:.6f}%;width:{width:.6f}%"></div></div><strong>{_display(result)}</strong></div>')
        vals = (r.quantity, r.price, r.variable_cost_per_unit, r.fixed_cost,
                r.budget.revenue, r.budget.total_cost, result, r.budget.margin_pct,
                r.budget.break_even_price, r.change_from_base)
        table.append(f'<tr><th scope="row">{label}</th>' + "".join(f"<td>{_display(v)}</td>" for v in vals) + "</tr>")
    return """<!doctype html>
<html lang="pt-BR"><head><meta charset="utf-8"><meta http-equiv="Content-Security-Policy" content="default-src 'none'; script-src 'none'; style-src 'unsafe-inline'; connect-src 'none'; object-src 'none'; base-uri 'none'; form-action 'none'"><meta name="referrer" content="no-referrer">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>AgroFinBR | Cenários agrofinanceiros</title>
<style>
:root{color-scheme:light;--ink:#18332d;--muted:#526862;--line:#d9e4df}
*{box-sizing:border-box}body{margin:0;background:#f4f7f5;color:var(--ink);font:16px/1.5 system-ui,sans-serif}main{max-width:1200px;margin:auto;padding:28px 20px 56px}
h1{margin:0 0 6px;line-height:1.2}h2{font-size:1.2rem;margin:24px 0 12px}.muted{color:var(--muted)}
.panel{background:white;border:1px solid var(--line);border-radius:12px;padding:18px;margin-top:20px}.chart-key{display:flex;flex-wrap:wrap;align-items:center;gap:.5rem 1.25rem;margin:10px 0}.chart-key-item{display:inline-flex;align-items:center;gap:8px;font-weight:600;font-size:14px}.chart-sample{display:inline-block;width:36px;height:12px;border-radius:3px;flex:none;background:#247451}.chart-sample.loss-sample{background:#ac4542}.chart-sample.zero-sample{background:linear-gradient(to right,transparent calc(50% - .5px),#81948d calc(50% - .5px),#81948d calc(50% + .5px),transparent calc(50% + .5px));height:20px}.chartrow{display:grid;grid-template-columns:minmax(100px,170px) minmax(90px,1fr) minmax(70px,120px);gap:10px;align-items:center;margin:12px 0}.chartrow strong{text-align:right;font-variant-numeric:tabular-nums;overflow-wrap:anywhere}.track{position:relative;background:#edf3ef;height:22px;border-radius:4px}.zero{position:absolute;left:50%;height:100%;border-left:1px solid #81948d}.bar{position:absolute;top:2px;bottom:2px;border-radius:3px}.gain{background:#247451}.loss{background:#ac4542}.scroll{overflow-x:auto}table{border-collapse:collapse;width:100%;font-size:14px}th,td{padding:10px;border-bottom:1px solid var(--line);text-align:right;white-space:nowrap}th:first-child{text-align:left}thead{background:#eff4f0}caption{text-align:left;margin:0 0 8px}.note{font-size:14px;color:var(--muted)}
@media(max-width:500px){.chartrow{grid-template-columns:95px 1fr 80px;font-size:12px}.panel{padding:12px}main{padding:20px 12px}}
@media print{body{background:white}.panel{break-inside:avoid}.scroll{overflow:visible}table{font-size:9px}th,td{white-space:normal;padding:4px}}
</style></head><body><main>
<h1>AgroFinBR | Cenários agrofinanceiros</h1>
<p class="muted">Análise determinística de sensibilidade do orçamento rural.</p>
<section class="panel" aria-labelledby="chart-title"><h2 id="chart-title">Resultado operacional por cenário (R$)</h2><p class="note">Esquerda do eixo: prejuízo. Direita: resultado positivo. Escala comum em todos os cenários.</p><div class="chart-key" id="chart-key" aria-label="Legenda do gráfico"><span class="chart-key-item"><span class="chart-sample loss-sample" aria-hidden="true"></span>Negativo (esquerda)</span><span class="chart-key-item"><span class="chart-sample zero-sample" aria-hidden="true"></span>Zero</span><span class="chart-key-item"><span class="chart-sample" aria-hidden="true"></span>Positivo (direita)</span></div><p id="chart-scale" class="note">""" + scale_note + """</p><div role="group" aria-label="Resultado operacional por cenário" aria-describedby="chart-key chart-scale">
""" + "".join(bars) + """</div></section>
<section class="panel"><h2>Premissas e resultados</h2><div class="scroll"><table><caption>Unidades consistentes; valores monetários em R$.</caption><thead><tr><th scope="col">Cenário</th><th scope="col">Quantidade</th><th scope="col">Preço/un.</th><th scope="col">Custo var./un.</th><th scope="col">Custo fixo</th><th scope="col">Receita</th><th scope="col">Custo total</th><th scope="col">Resultado</th><th scope="col">Margem (%)</th><th scope="col">Equilíbrio/un.</th><th scope="col">Dif. base</th></tr></thead><tbody>""" + "".join(table) + """</tbody></table></div></section>
<p class="note">Exercício hipotético, não previsão ou recomendação financeira. Considera apenas custos informados; não equivale necessariamente a lucro líquido. “—” indica medida indefinida. Os cálculos usam Decimal; a apresentação arredonda a duas casas. O arquivo não carrega recursos externos.</p>
</main></body></html>
"""
