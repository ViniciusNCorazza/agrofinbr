"""Twelve-month cash liquidity and simplified debt-service coverage.

Cash basis only. All amounts are in the same currency. There is no automatic
credit approval, scoring, probability of default, pricing or refinancing.
"""
from dataclasses import dataclass
from decimal import Decimal, localcontext
from collections.abc import Iterable
from itertools import islice
from .finance import _d, _nonnegative

D = Decimal
MONTHS = 12
LIMIT = D("1e18")


@dataclass(frozen=True)
class CashMonth:
    receipts: Decimal
    operating_costs: Decimal
    taxes_withdrawals: Decimal = D(0)
    capital_spending: Decimal = D(0)
    debt_service: Decimal = D(0)
    financing_inflows: Decimal = D(0)


@dataclass(frozen=True)
class LiquidityMonth:
    month: int
    opening_cash: Decimal
    receipts: Decimal
    operating_costs: Decimal
    taxes_withdrawals: Decimal
    capital_spending: Decimal
    debt_service: Decimal
    financing_inflows: Decimal
    cash_before_debt: Decimal
    net_cash_flow: Decimal
    closing_cash: Decimal
    reserve_shortfall: Decimal


@dataclass(frozen=True)
class LiquidityReport:
    opening_cash: Decimal
    minimum_reserve: Decimal
    receipts: Decimal
    operating_costs: Decimal
    taxes_withdrawals: Decimal
    capital_spending: Decimal
    debt_service: Decimal
    financing_inflows: Decimal
    cash_before_debt: Decimal
    cash_after_debt: Decimal
    coverage_ratio: Decimal | None
    closing_cash: Decimal
    minimum_cash: Decimal
    minimum_cash_month: int
    months_below_reserve: tuple[int, ...]
    maximum_reserve_shortfall: Decimal
    required_opening_cash: Decimal
    rows: tuple[LiquidityMonth, ...]


def _amounts(*values):
    result = _nonnegative(*values)
    if any(v > LIMIT for v in result):
        raise ValueError("Cash amounts must not exceed 1e18.")
    return result


def _months(months: Iterable[CashMonth]) -> tuple[CashMonth, ...]:
    data = tuple(islice(months, MONTHS + 1))
    if len(data) != MONTHS:
        raise ValueError("Provide exactly 12 consecutive monthly cash flows.")
    out = []
    for m in data:
        if not isinstance(m, CashMonth):
            raise ValueError("Each month must be a CashMonth.")
        out.append(CashMonth(*_amounts(m.receipts, m.operating_costs,
                                      m.taxes_withdrawals, m.capital_spending,
                                      m.debt_service, m.financing_inflows)))
    return tuple(out)


def _shock(value):
    pct = _d(value)
    if not -100 <= pct <= 1000:
        raise ValueError("Shock must be between -100% and +1000%.")
    return 1 + pct / 100


def cash_liquidity(months: Iterable[CashMonth], opening_cash=0,
                   minimum_reserve=0) -> LiquidityReport:
    """Project monthly balances without assuming automatic additional credit.

    Cash before debt is receipts minus operating costs, taxes/withdrawals
    and capital spending. Coverage divides this annual total by scheduled
    principal plus interest actually included in debt_service; new financing
    is excluded from coverage. The ratio is a simplified cash-budget metric,
    not the formal accounting term-debt coverage ratio or a bank credit rule.
    The minimum balance includes time zero (month 0). Negative balances
    are modeled unmet cash needs, not an authorized overdraft.
    """
    data = _months(months)
    cash, reserve = _amounts(opening_cash, minimum_reserve)
    with localcontext() as ctx:
        ctx.prec = 40
        balance, min_cash, min_month = cash, cash, 0
        rows = []
        for i, m in enumerate(data, 1):
            before = m.receipts - m.operating_costs - m.taxes_withdrawals - m.capital_spending
            net = before - m.debt_service + m.financing_inflows
            close = balance + net
            rows.append(LiquidityMonth(i, balance, m.receipts, m.operating_costs,
                                      m.taxes_withdrawals, m.capital_spending,
                                      m.debt_service, m.financing_inflows,
                                      before, net, close, max(D(0), reserve - close)))
            if close < min_cash:
                min_cash, min_month = close, i
            balance = close
        totals = [sum((getattr(m, field) for m in data), D(0))
                  for field in ("receipts", "operating_costs", "taxes_withdrawals",
                                "capital_spending", "debt_service", "financing_inflows")]
        receipts, operating, taxes, capital, debt, funding = totals
        available = receipts - operating - taxes - capital
        return LiquidityReport(cash, reserve, *totals, available, available - debt,
                               available / debt if debt else None, balance,
                               min_cash, min_month,
                               tuple(row.month for row in rows if row.reserve_shortfall > 0),
                               max(D(0), reserve - min_cash),
                               max(D(0), cash + reserve - min_cash), tuple(rows))


def liquidity_stress(months: Iterable[CashMonth], opening_cash=0,
                     minimum_reserve=0, *, receipts_change_pct=-20,
                     operating_costs_change_pct=15) -> dict[str, LiquidityReport]:
    """Compare base and deterministic stress; shocks apply to each month.

    Other outflows and financing inflows retain their original amounts/timing.
    Scenarios are assumptions, not predictions. No probability is assigned.
    """
    data = _months(months)
    with localcontext() as ctx:
        ctx.prec = 40
        rf, cf = _shock(receipts_change_pct), _shock(operating_costs_change_pct)
        stressed = [CashMonth(m.receipts * rf, m.operating_costs * cf,
                              m.taxes_withdrawals, m.capital_spending,
                              m.debt_service, m.financing_inflows) for m in data]
        return {"base": cash_liquidity(data, opening_cash, minimum_reserve),
                "stress": cash_liquidity(stressed, opening_cash, minimum_reserve)}
