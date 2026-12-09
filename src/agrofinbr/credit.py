"""Monthly BCB statistics of directed rural credit to individuals (PF).

Amounts are nominal BRL millions. These series do not cover all rural
credit operations. Originations are flows; portfolio balances are stocks.
"""
import csv
from dataclasses import dataclass
from datetime import date
from decimal import Decimal, localcontext
from io import StringIO

from .bcb import Observation, sgs
from .http import DataSourceError


@dataclass(frozen=True)
class RuralCreditMonth:
    month: date
    originations_brl_million: Decimal
    balance_brl_million: Decimal


@dataclass(frozen=True)
class RuralCreditYear:
    year: int
    months: tuple[RuralCreditMonth, ...]
    total_originations_brl_million: Decimal
    year_end_balance_brl_million: Decimal


def _monthly_values(rows: list[Observation], year: int, code: int) -> dict[int, Decimal]:
    values = {}
    for point in rows:
        if (point.series != code or point.unit != "BRL million"
                or point.date.year != year or not point.value.is_finite()
                or point.value < 0 or point.date.month in values):
            raise DataSourceError(f"SGS {code}: invalid or duplicate monthly observation.")
        values[point.date.month] = point.value
    missing = sorted(set(range(1, 13)) - values.keys())
    if missing:
        raise DataSourceError(f"SGS {code}: incomplete year {year}; missing months {missing}.")
    return values


def rural_credit_year(year: int, *, timeout: float = 30) -> RuralCreditYear:
    """Return twelve months for a finished calendar year.

    Raise DataSourceError if the source lacks any month. Never fill missing
    periods with zero. The yearly balance is December's stock, not a sum.
    """
    if isinstance(year, bool) or not isinstance(year, int) or not 2012 <= year < date.today().year:
        raise ValueError("year must be a finished calendar year from 2012 onward.")
    start, end = date(year, 1, 1), date(year, 12, 31)
    flows = _monthly_values(sgs("rural_credit_pf_originations", start, end, timeout=timeout), year, 20701)
    stocks = _monthly_values(sgs("rural_credit_pf_balance", start, end, timeout=timeout), year, 20609)
    months = tuple(RuralCreditMonth(date(year, m, 1), flows[m], stocks[m]) for m in range(1, 13))
    with localcontext() as ctx:
        ctx.prec = 40
        total_originations = sum(flows.values(), Decimal(0))
    return RuralCreditYear(year, months, total_originations, stocks[12])


def credit_csv(report: RuralCreditYear) -> str:
    """Return a portable CSV of the monthly data, with explicit units and source codes."""
    output = StringIO(newline="")
    writer = csv.writer(output, lineterminator="\n")
    writer.writerow(["month", "originations_sgs_20701_brl_million", "balance_sgs_20609_brl_million"])
    for row in report.months:
        writer.writerow([row.month.isoformat(), format(row.originations_brl_million, "f"),
                         format(row.balance_brl_million, "f")])
    return output.getvalue()
