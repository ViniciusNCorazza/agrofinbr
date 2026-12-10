"""Bounded local scenario studies, preserving existing V1/V2 cash projects.

Input files store assumptions only. No automatic reconciliation between
economic risk, settlement liquidity, and dated cash-flow components.
"""
from dataclasses import dataclass
from decimal import Decimal, localcontext
from html import escape
import json
import re
from .project import (ProjectReport, PeriodReport, analyze_project, read_project,
                      _local_text, _arr, _period, _code, _reject, project_json)
from .risk import Triangular, RiskAssumptions
from .portfolio import PortfolioActivity, PortfolioRisk, simulate_portfolio_risk
from .succession import SuccessionShare, SuccessionReport, succession_scenario
from .reporting import project_report_html, _money, _number, _percent, _table

D = Decimal
SCHEMA = "agrofinbr-study-v1"
MODULE_SCHEMA = "agrofinbr-modules-v1"
MAX_STUDY_BYTES = 2 * 1024 * 1024
MAX_MODULE_BYTES = 65536
MAX_CASES = 4
MAX_ACTIVITY_DRAWS = 2_000_000


def _decimal(value, *, signed=False, places=6, limit=D("1e16")):
    if not isinstance(value, str) or not re.fullmatch(
            ("-?" if signed else "") + rf"[0-9]{{1,17}}(?:\.[0-9]{{1,{places}}})?", value):
        raise ValueError("Use decimal strings without exponent or grouping.")
    result = D(value)
    if result.copy_abs() > limit:
        raise ValueError("Scenario input exceeds supported range.")
    return result


def _integer(value, low, high):
    if not isinstance(value, str) or not re.fullmatch(r"[0-9]{1,10}", value):
        raise ValueError("Use unsigned integer strings.")
    result = int(value)
    if not low <= result <= high:
        raise ValueError("Integer outside supported range.")
    return result


def _tri(values):
    return Triangular(*(_decimal(x, limit=D("1e12")) for x in _arr(values, 3)))


@dataclass(frozen=True)
class ModuleInputs:
    period_start: str
    risk: tuple | None
    succession: tuple | None


def _modules(data):
    schema, start, risk, succession = _arr(data, 4)
    if schema != MODULE_SCHEMA:
        raise ValueError("Unsupported module schema.")
    _period(start)
    risk_args = succession_args = None
    if _arr(risk):
        samples, seed, target, shared, activities = _arr(risk, 5)
        n, seed = _integer(samples, 100, 50000), _integer(seed, 1, 4294967295)
        target = _decimal(target, signed=True)
        shared = _tri(shared)
        if not 1 <= len(_arr(activities)) <= 20:
            raise ValueError("Provide 1 to 20 portfolio activities.")
        items = []
        for row in activities:
            code, inputs, coupling, weight = _arr(row, 4)
            q,p,v,f = map(_tri, _arr(inputs, 4))
            items.append(PortfolioActivity(code, RiskAssumptions(q,p,v,f,_decimal(coupling,signed=True)),
                                           _decimal(weight)))
        if len({a.code for a in items}) != len(items):
            raise ValueError("Duplicate portfolio activity code.")
        risk_args = (tuple(items), shared, target, n, seed)
    if _arr(succession):
        amounts, shares = _arr(succession, 2)
        amounts = tuple(_decimal(x, places=2, limit=D("1e15")) for x in _arr(amounts, 6))
        if not 1 <= len(_arr(shares)) <= 100:
            raise ValueError("Provide 1 to 100 hypothetical shares.")
        shares = tuple(SuccessionShare(code, _integer(share,0,10000), _integer(cash,0,10000))
                       for code,share,cash in (_arr(r,3) for r in shares))
        # Validate settlement and share reconciliation without storing a derived result.
        _settlement(amounts, shares)
        succession_args = (amounts, shares)
    if risk_args is None and succession_args is None:
        raise ValueError("A module file must contain at least one set of assumptions.")
    return ModuleInputs(start, risk_args, succession_args)


def _settlement(amounts, shares):
    liquid, nonliquid, debt, due, costs, reserve = amounts
    return succession_scenario(liquid, nonliquid, debt, debt_due_now=due, transfer_costs=costs,
                               minimum_reserve=reserve, shares=shares)


def _load(text, limit):
    if not isinstance(text, str) or len(text) > limit:
        raise ValueError("Local scenario file exceeds supported size.")
    try:
        if len(text.encode("utf-8")) > limit:
            raise ValueError("Local scenario file exceeds supported size.")
        return json.loads(text.removeprefix("\ufeff"), object_pairs_hook=_reject,
                          parse_int=_reject, parse_float=_reject, parse_constant=_reject)
    except (ValueError, TypeError, RecursionError, UnicodeError):
        raise ValueError("Invalid local scenario JSON; use arrays and strings only.") from None


def parse_modules_json(text):
    data = _load(text, MAX_MODULE_BYTES)
    _modules(data)
    return data


def read_modules(path):
    return parse_modules_json(_local_text(path, MAX_MODULE_BYTES))


def _validated(data):
    schema, baseline, cases = _arr(data, 3)
    if schema != SCHEMA or not 1 <= len(_arr(cases)) <= MAX_CASES:
        raise ValueError("Provide 1 to 4 cases in a supported study schema.")
    _code(baseline)
    out, seen, periods, anchor, draws = [], set(), None, None, 0
    for row in cases:
        code, cash, raw_modules = _arr(row, 3)
        _code(code)
        if code in seen:
            raise ValueError("Study case codes must be distinct.")
        seen.add(code)
        project_json(cash)  # independently enforce embedded project size
        project = analyze_project(cash)
        starts = tuple(p.start for p in project.periods)
        if periods is None:
            periods = starts
        if periods != starts:
            raise ValueError("All cases must use identical calendar period starts.")
        modules = _modules(raw_modules) if _arr(raw_modules) else None
        if modules:
            if modules.period_start not in starts:
                raise ValueError("Module reference period must be in its cash project.")
            if anchor is None:
                anchor = modules.period_start
            if anchor != modules.period_start:
                raise ValueError("Compare additional modules using the same reference period.")
            if modules.risk:
                draws += len(modules.risk[0]) * modules.risk[3]
                if draws > MAX_ACTIVITY_DRAWS:
                    raise ValueError("Study exceeds 2 million activity-sample evaluations.")
        out.append((code, project, modules))
    if baseline not in seen:
        raise ValueError("Baseline case is not present.")
    return baseline, tuple(out)


def parse_study_json(text):
    data = _load(text, MAX_STUDY_BYTES)
    _validated(data)
    return data


def read_study(path):
    return parse_study_json(_local_text(path, MAX_STUDY_BYTES))


def study_json(data):
    _validated(data)
    result = json.dumps(data, ensure_ascii=True, separators=(",", ":")) + "\n"
    if len(result.encode("utf-8")) > MAX_STUDY_BYTES:
        raise ValueError("Study exceeds 2 MiB.")
    return result


def pack_study(baseline, cases):
    """Combine existing local project and module files. No file is overwritten."""
    if not isinstance(cases, (list, tuple)) or not 1 <= len(cases) <= MAX_CASES:
        raise ValueError("Provide 1 to 4 case specifications.")
    rows = []
    for code, project_path, module_path in cases:
        rows.append([code, read_project(project_path), [] if module_path == "-" else read_modules(module_path)])
    data = [SCHEMA, baseline, rows]
    study_json(data)
    return data


@dataclass(frozen=True)
class CaseResult:
    code: str
    project: ProjectReport
    module_period_start: str | None
    risk: PortfolioRisk | None
    succession: SuccessionReport | None


@dataclass(frozen=True)
class PeriodComparison:
    case: str
    period_start: str
    base_closing_cash: Decimal
    stress_closing_cash: Decimal
    base_reserve_shortfall: Decimal
    stress_reserve_shortfall: Decimal
    base_coverage_ratio: Decimal | None
    stress_coverage_ratio: Decimal | None
    base_first_negative_month: int | None
    stress_first_negative_month: int | None
    known_future_debt_service: Decimal
    unknown_future_debt_components: tuple[str, ...]
    delta_base_closing_vs_baseline: Decimal
    delta_stress_shortfall_vs_baseline: Decimal | None
    opening_cash: Decimal
    minimum_reserve: Decimal
    receipts_shock_pct: Decimal
    operating_costs_shock_pct: Decimal
    same_opening_cash: bool
    same_stress_and_reserve: bool
    delta_net_cash_flow_vs_baseline: Decimal


@dataclass(frozen=True)
class ModuleComparison:
    case: str
    reference_period: str | None
    mean_operating_result: float | None
    loss_frequency: float | None
    target_result: float | None
    frequency_below_target: float | None
    delta_loss_frequency_vs_baseline: float | None
    delta_below_target_vs_baseline: float | None
    settlement_reserve_shortfall: Decimal | None
    delta_settlement_shortfall_vs_baseline: Decimal | None


@dataclass(frozen=True)
class StudyReport:
    baseline: str
    cases: tuple[CaseResult, ...]
    periods: tuple[PeriodComparison, ...]
    modules: tuple[ModuleComparison, ...]


def _first_negative(report):
    return next((r.month for r in report.rows if r.closing_cash < 0), None)


def _period_comparison(code, p, b, assumptions, base_assumptions):
    with localcontext() as ctx:
        ctx.prec = 40
        receipts_shock, costs_shock = map(D, assumptions)
        same_stress = (p.base.minimum_reserve == b.base.minimum_reserve
                       and tuple(map(D, assumptions)) == tuple(map(D, base_assumptions)))
        return PeriodComparison(code, p.start, p.base.closing_cash, p.stress.closing_cash,
                                p.base.maximum_reserve_shortfall, p.stress.maximum_reserve_shortfall,
                                p.base.coverage_ratio, p.stress.coverage_ratio,
                                _first_negative(p.base), _first_negative(p.stress),
                                p.known_future_debt_service, p.unknown_future_debt_components,
                                p.base.closing_cash-b.base.closing_cash,
                                p.stress.maximum_reserve_shortfall-b.stress.maximum_reserve_shortfall
                                if same_stress else None,
                                p.base.opening_cash,p.base.minimum_reserve,receipts_shock,costs_shock,
                                p.base.opening_cash==b.base.opening_cash,same_stress,
                                (p.base.closing_cash-p.base.opening_cash)
                                -(b.base.closing_cash-b.base.opening_cash))


def analyze_study(data):
    """Compare alternatives, not a probability of one case outperforming another.

    Case periods are identical, nominal BRL. Modules have a common reference
    period but remain standalone assumptions. Differences in simulated loss
    frequencies are descriptive; different seeds, parameters and sample sizes
    are allowed and disclosed. Target-frequency differences require equal
    targets. Missing modules/coverage remain None, not zero.
    """
    baseline, specs = _validated(data)
    cases = []
    for code, project, modules in specs:
        risk = succession = None
        if modules and modules.risk:
            items, shared, target, n, seed = modules.risk
            risk = simulate_portfolio_risk(items, shared_cost=shared, target_result=target,
                                           samples=n, seed=seed)
        if modules and modules.succession:
            succession = _settlement(*modules.succession)
        cases.append(CaseResult(code, project, modules.period_start if modules else None, risk, succession))
    base = next(c for c in cases if c.code == baseline)
    assumptions = {row[0]: {p[0]: (p[3],p[4]) for p in row[1][1]} for row in data[2]}
    periods = tuple(_period_comparison(c.code,p,b,assumptions[c.code][p.start],
                                      assumptions[baseline][b.start]) for c in cases
                    for p,b in zip(c.project.periods,base.project.periods))
    results = []
    with localcontext() as ctx:
        ctx.prec = 40
        for c in cases:
            r,b,s,bs = c.risk,base.risk,c.succession,base.succession
            results.append(ModuleComparison(
                c.code,c.module_period_start,r.summary.mean if r else None,
                r.summary.fraction_negative if r else None,r.target_result if r else None,
                r.fraction_below_target if r else None,
                r.summary.fraction_negative-b.summary.fraction_negative if r and b else None,
                r.fraction_below_target-b.fraction_below_target
                if r and b and r.target_result==b.target_result else None,
                s.reserve_shortfall if s else None,
                s.reserve_shortfall-bs.reserve_shortfall if s and bs and s.minimum_reserve==bs.minimum_reserve else None))
    return StudyReport(baseline, tuple(cases), periods, tuple(results))


def _freq(v):
    return "Não informado" if v is None else _percent(v)


def _delta_pp(v):
    return "Não comparável" if v is None else format(v*100, "+.2f").replace(".",",")+" p.p."


def study_report_html(report, *, audience="analyst"):
    """One local HTML report, with comparison and full traceability by case."""
    if not isinstance(report, StudyReport) or audience not in ("producer","analyst"):
        raise ValueError("Expected a StudyReport and producer or analyst audience.")
    shell = project_report_html(report.cases[0].project)
    head = shell.split("</head><body>",1)[0] + "</head><body>"
    head = head.replace("AgroFinBR | Relatório agrofinanceiro", "AgroFinBR | Estudo comparativo")
    out = [head, "<header><h1>Estudo comparativo da propriedade</h1><p>Cenário de referência: "+
           escape(report.baseline)+" · Visão "+("produtor" if audience=="producer" else "analista")+"</p></header>",
           "<p>Alternativas hipotéticas, em reais nominais e mesmos períodos. Não é aprovação de crédito, recomendação de investimento ou parecer jurídico. Não some resultados operacionais simulados ou liquidação patrimonial aos fluxos de caixa sem reconciliação explícita.</p>",
           "<h2>Comparação de caixa e reserva</h2>",
           _table(("Cenário","Período","Caixa final base","Caixa final estresse","Insuficiência base","Insuficiência estresse","Variação do caixa base","Variação da insuficiência estresse"),
                  ((p.case,p.period_start,_money(p.base_closing_cash),_money(p.stress_closing_cash),
                    _money(p.base_reserve_shortfall),_money(p.stress_reserve_shortfall),
                    _money(p.delta_base_closing_vs_baseline),
                    "Não comparável" if p.delta_stress_shortfall_vs_baseline is None else _money(p.delta_stress_shortfall_vs_baseline))
                   for p in report.periods)),
           "<p>Insuficiência: maior diferença para a reserva mínima, inclusive no início do período. Variações são cenário menos referência; menor insuficiência não comprova viabilidade. A diferença de insuficiência é omitida se reservas ou choques diferirem. Caixa final pode variar apenas pelo caixa inicial.</p>",
           "<h2>Premissas e comparabilidade</h2>",
           _table(("Cenário","Período","Caixa inicial","Reserva","Choque receitas (%)","Choque custos (%)","Mesmo caixa inicial?","Mesmo estresse e reserva?","Variação do fluxo líquido (sem caixa inicial)"),
                  ((p.case,p.period_start,_money(p.opening_cash),_money(p.minimum_reserve),
                    _number(p.receipts_shock_pct),_number(p.operating_costs_shock_pct),
                    "Sim" if p.same_opening_cash else "Não",
                    "Sim" if p.same_stress_and_reserve else "Não",
                    _money(p.delta_net_cash_flow_vs_baseline)) for p in report.periods)),
           "<h2>Primeiro mês com caixa negativo</h2>",
           _table(("Cenário","Período","Base (mês relativo)","Estresse (mês relativo)"),
                  ((p.case,p.period_start,p.base_first_negative_month or "Nenhum",
                    p.stress_first_negative_month or "Nenhum") for p in report.periods))]
    if audience=="analyst":
        out.extend(["<h2>Capacidade de pagamento e compromissos</h2>",
                    _table(("Cenário","Período","Cobertura base","Cobertura estresse","Pagamentos futuros conhecidos","Componentes sem informação"),
                           ((p.case,p.period_start,_number(p.base_coverage_ratio),_number(p.stress_coverage_ratio),
                             _money(p.known_future_debt_service),", ".join(p.unknown_future_debt_components) or "Nenhum declarado")
                            for p in report.periods)),
                    "<p>Cobertura simplificada, não score. Pagamentos futuros não representam saldo devedor nem devem ser somados entre exercícios.</p>"])
    out.extend(["<h2>Risco e continuidade patrimonial</h2>",
                _table(("Cenário","Período de referência","Resultado médio","Frequência de prejuízo","Variação da frequência","Resultado-alvo","Frequência abaixo do alvo","Variação abaixo do alvo","Insuficiência patrimonial de caixa","Variação da insuficiência"),
                       ((m.case,m.reference_period or "Não informado",_money(m.mean_operating_result),
                         _freq(m.loss_frequency),_delta_pp(m.delta_loss_frequency_vs_baseline),
                         _money(m.target_result),_freq(m.frequency_below_target),
                         _delta_pp(m.delta_below_target_vs_baseline),
                         _money(m.settlement_reserve_shortfall),"Não comparável" if m.delta_settlement_shortfall_vs_baseline is None else _money(m.delta_settlement_shortfall_vs_baseline))
                        for m in report.modules)),
                "<p>Frequências condicionadas a hipóteses; diferenças em pontos percentuais não são probabilidades de uma alternativa superar outra. Alvos distintos não são comparados. Diferença de insuficiência patrimonial exige a mesma reserva. Ausência de dados não significa zero.</p>"])
    if audience=="producer":
        out.append("<h2>Questões para decidir com seu assessor</h2><p>Há recursos suficientes no mês de menor caixa? O cenário depende de novos financiamentos? É possível cumprir pagamentos futuros? As premissas de preço, produtividade, custos e divisão patrimonial foram verificadas? Confira o detalhamento abaixo.</p>")
    for c in report.cases:
        out.append("<section><h2>Detalhamento: "+escape(c.code)+"</h2>")
        if c.module_period_start:
            out.append("<p>Período de referência dos módulos: "+escape(c.module_period_start)+".</p>")
        detail = project_report_html(c.project,portfolio=c.risk,succession=c.succession)
        body = detail.split("</head><body>",1)[1].rsplit("</body></html>",1)[0]
        # Keep the per-case sections but avoid repeated top-level headings.
        body = body.split("</header>",1)[1]
        out.extend((body,"</section>"))
    out.append("</body></html>")
    return "\n".join(out)


def study_template():
    """A fully fictional example with two alternatives; no external data."""
    cash = lambda receipt: ["agrofinbr-project-v2",
        [["2026-01","10000.00","5000.00","-20.00","15.00",
          [["crop","activity",[[receipt,"1000.00","0.00","0.00","0.00","0.00"] for _ in range(12)],""]]]],[]]
    modules = lambda price: [MODULE_SCHEMA,"2026-01",
        ["1000","42","0",["0","0","0"],
         [["A1",[["1000","1000","1000"],[price,price,price],["75","75","75"],["20000","20000","20000"]],"0","0"]]],
        [["100000","900000","200000","100000","50000","20000"],
         [["P1","5000","10000"],["P2","5000","0"]]]]
    return [SCHEMA,"base",[["base",cash("2000.00"),modules("120")],
                           ["alternativa",cash("2500.00"),modules("130")]]]
