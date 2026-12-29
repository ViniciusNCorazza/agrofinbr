"""Periodic cash flow analysis and fixed-rate financing scenarios.

Amounts use Decimal. All rates are effective percentages per stated period.
No taxes, working capital, residual values or funding fees are assumed.
"""
import csv
from io import StringIO
from dataclasses import dataclass
from decimal import Decimal, localcontext
from itertools import islice
from collections.abc import Iterable, Mapping

from .finance import _d, _nonnegative

D = Decimal
MAX_PERIODS = 600


def _flows(values: Iterable) -> tuple[Decimal, ...]:
    if isinstance(values, (str, bytes)):
        raise ValueError("Use an iterable of individual cash flows.")
    flows = tuple(_d(v) for v in islice(values, MAX_PERIODS + 2))
    if not 2 <= len(flows) <= MAX_PERIODS + 1:
        raise ValueError("Provide time-zero cash flow and 1 to 600 subsequent periods.")
    if any(v.copy_abs() > D("1e24") for v in flows):
        raise ValueError("Cash flow magnitude must not exceed 1e24.")
    return flows


def _discount(rate_pct) -> Decimal:
    rate = _d(rate_pct)
    if not -100 < rate <= D("1e6"):
        raise ValueError("Effective discount rate must be > -100% and <= 1000000%.")
    return rate


@dataclass(frozen=True)
class CashFlowRow:
    period: int
    cash_flow: Decimal
    discounted_cash_flow: Decimal
    cumulative_cash_flow: Decimal
    cumulative_discounted_cash_flow: Decimal


@dataclass(frozen=True)
class InvestmentResult:
    discount_rate_pct: Decimal
    periods: int
    net_present_value: Decimal
    internal_rate_of_return_pct: Decimal | None
    irr_status: str
    simple_payback_periods: Decimal | None
    discounted_payback_periods: Decimal | None
    final_cash_flow: Decimal
    rows: tuple[CashFlowRow, ...]
    sustained_simple_payback_periods: Decimal | None = None
    sustained_discounted_payback_periods: Decimal | None = None
    peak_cash_deficit: Decimal = D(0)
    peak_cash_deficit_period: int | None = None


def _polynomial(flows, factor):
    value = D(0)
    for v in reversed(flows):
        value = value * factor + v
    return value


def _irr(flows):
    # Conventional projects have a strictly monotonic NPV in the positive
    # discount factor q = 1/(1+r). Reject ambiguous/nonconventional streams.
    if flows[0] >= 0:
        return None, "no_initial_outflow"
    if any(v < 0 for v in flows[1:]):
        return None, "nonconventional_cash_flows"
    if not any(v > 0 for v in flows[1:]):
        return None, "no_positive_inflows"
    at_one = _polynomial(flows, D(1))
    if at_one == 0:
        return D(0), "ok"
    if at_one > 0:
        high = D(1)
        low = high / 2
        for _ in range(512):
            if _polynomial(flows, low) <= 0:
                break
            high, low = low, low / 2
        else:
            return None, "outside_numeric_range"
    else:
        low, high = D(1), D(2)
        for _ in range(512):
            if _polynomial(flows, high) >= 0:
                break
            low, high = high, high * 2
        else:
            return None, "outside_numeric_range"
    for _ in range(180):
        middle = (low + high) / 2
        y = _polynomial(flows, middle)
        if y == 0 or high - low <= middle * D("1e-32"):
            break
        if y < 0:
            low = middle
        else:
            high = middle
    rate = (1 / middle - 1) * 100
    if rate <= -100:
        return None, "outside_numeric_range"
    return rate, "ok"


def _paybacks(balances):
    """First recovery and recovery sustained through the supplied horizon."""
    if balances[0] >= 0:
        return None, None
    first = sustained = None
    for t, (before, after) in enumerate(zip(balances, balances[1:])):
        if after < 0:
            sustained = None
        elif before < 0:
            sustained = D(t) - before / (after - before)
            if first is None:
                first = sustained
    return first, sustained


def evaluate_investment(cash_flows: Iterable, discount_rate_pct) -> InvestmentResult:
    """Time-zero flow followed by equally spaced, end-of-period cash flows.

    VPL (NPV) supports any cash flow signs. TIR (IRR) is returned only for
    negative initial flow followed by nonnegative flows with a positive inflow.
    Payback is first recovery; later losses may reverse it. Interpolation
    assumes uniform flow within the recovery period; no recovery means None.
    Sustained payback requires all subsequent balances to stay nonnegative.
    Peak deficit includes time zero and assumes no opening cash reserve.
    """
    flows, rate = _flows(cash_flows), _discount(discount_rate_pct)
    with localcontext() as ctx:
        ctx.prec = 40
        # Carry the balance in period-t money. Discounting it only after
        # netting the current flow avoids a rounded reciprocal at break-even.
        growth = (D(100) + rate) / 100
        power = D(1)
        cumulative = D(0)
        balance = D(0)
        rows = []
        for t, v in enumerate(flows):
            discounted = v / power
            cumulative += v
            balance = balance.fma(growth, v)
            discounted_cumulative = balance / power
            rows.append(CashFlowRow(t, v, discounted, cumulative, discounted_cumulative))
            power *= growth
        irr, status = _irr(flows)
        simple, sustained = _paybacks([row.cumulative_cash_flow for row in rows])
        discounted_first, discounted_sustained = _paybacks(
            [row.cumulative_discounted_cash_flow for row in rows])
        lowest = min(rows, key=lambda row: row.cumulative_cash_flow)
        deficit = max(D(0), -lowest.cumulative_cash_flow)
        return InvestmentResult(rate, len(flows) - 1, discounted_cumulative,
                                irr, status, simple, discounted_first, cumulative, tuple(rows),
                                sustained, discounted_sustained, deficit,
                                lowest.period if deficit else None)


def compare_investments(projects: Mapping[str, Iterable], discount_rate_pct) -> dict[str, InvestmentResult]:
    """Compare named projects on the same date, currency, horizon and period.

    The caller is responsible for consistent cash flow definitions and price
    basis (real or nominal). No ranking or investment decision is automatic.
    """
    if not isinstance(projects, Mapping) or len(projects) < 2:
        raise ValueError("Provide at least two named projects.")
    results = {}
    for name, values in projects.items():
        if not isinstance(name, str) or not name.strip() or name.strip() in results:
            raise ValueError("Project names must be nonempty and unique.")
        results[name.strip()] = evaluate_investment(values, discount_rate_pct)
    if len({r.periods for r in results.values()}) != 1:
        raise ValueError("All compared projects must have the same number of periods.")
    return results


@dataclass(frozen=True)
class LoanInstallment:
    month: int
    opening_balance: Decimal
    amortization: Decimal
    interest: Decimal
    payment: Decimal
    closing_balance: Decimal


@dataclass(frozen=True)
class FinancingResult:
    method: str
    principal: Decimal
    monthly_rate_pct: Decimal
    months: int
    total_interest: Decimal
    total_paid: Decimal
    installments: tuple[LoanInstallment, ...]


def financing_schedule(principal, monthly_rate_pct, months: int, method="PRICE") -> FinancingResult:
    """Fixed-rate PRICE or SAC schedule, with no fees, grace or indexation.

    The principal is fully released at time zero. Installments are monthly,
    starting one month later. Values are calculated before currency rounding.
    """
    p, rate = _nonnegative(principal, monthly_rate_pct)
    if p <= 0 or p > D("1e24") or rate > 100:
        raise ValueError("Principal must be > 0 and <= 1e24; monthly rate must be <= 100%.")
    if isinstance(months, bool) or not isinstance(months, int) or not 1 <= months <= MAX_PERIODS:
        raise ValueError("months must be an integer from 1 to 600.")
    if not isinstance(method, str) or method.upper() not in ("PRICE", "SAC"):
        raise ValueError("method must be PRICE or SAC.")
    method = method.upper()
    with localcontext() as ctx:
        ctx.prec = 40
        r = rate / 100
        # Normalizing geometric weights avoids subtracting near-equal
        # values. Growth is bounded by 2 and the term by 600 months.
        growth = 1 + r
        weights = [growth ** i if method == "PRICE" else D(1)
                   for i in range(months)]
        total_weight = sum(weights, D(0))
        amounts = [p * w / total_weight for w in weights]
        balances = [D(0)] * (months + 1)
        for i in range(months - 1, -1, -1):
            balances[i] = balances[i + 1] + amounts[i]
        balances[0] = p
        # Divide once, after forming the payment. Adding independently rounded
        # components can put an exact half-cent below the rounding threshold.
        if method == "PRICE":
            fixed = p * growth ** months / total_weight
        rows = []
        for i, amort in enumerate(amounts):
            opening, closing = balances[i], balances[i + 1]
            interest = opening * r
            payment = fixed if method == "PRICE" else p * (1 + (months - i) * r) / months
            rows.append(LoanInstallment(i + 1, opening, amort, interest, payment, closing))
        if method == "SAC":
            total_interest = p * r * (months + 1) / 2
            total_paid = p + total_interest
        else:
            total_interest = sum((row.interest for row in rows), D(0))
            total_paid = p * growth ** months * months / total_weight
        return FinancingResult(method, p, rate, months, total_interest, total_paid, tuple(rows))


def _csv_report(header, rows) -> str:
    """Fixed labels and numeric cells only; no user-supplied text formulas."""
    output = StringIO(newline="")
    writer = csv.writer(output, lineterminator="\n")
    writer.writerow(header)
    for row in rows:
        writer.writerow([format(v, "f") if isinstance(v, Decimal) else v for v in row])
    return output.getvalue()


def investment_csv(result: InvestmentResult) -> str:
    """Export cash flow rows in BRL, using a dot decimal and comma delimiter."""
    return _csv_report(
        ["period", "cash_flow_brl", "discounted_cash_flow_brl",
         "cumulative_cash_flow_brl", "cumulative_discounted_cash_flow_brl"],
        ((row.period, row.cash_flow, row.discounted_cash_flow,
          row.cumulative_cash_flow, row.cumulative_discounted_cash_flow)
         for row in result.rows))


def financing_csv(result: FinancingResult) -> str:
    """Export numeric installment rows; no rounding during calculation."""
    return _csv_report(
        ["month", "opening_balance_brl", "amortization_brl", "interest_brl",
         "payment_brl", "closing_balance_brl"],
        ((row.month, row.opening_balance, row.amortization, row.interest,
          row.payment, row.closing_balance) for row in result.installments))
