"""Monthly BCB statistics of directed rural credit to individuals (PF).

Amounts are nominal BRL millions. These series do not cover all rural
credit operations. Originations are flows; portfolio balances are stocks.
"""
import csv
from dataclasses import dataclass
from datetime import date, datetime, timedelta, timezone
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


@dataclass(frozen=True)
class RuralCreditCropYear:
    start_year: int
    end_year: int
    months: tuple[RuralCreditMonth, ...]
    total_originations_brl_million: Decimal
    june_balance_brl_million: Decimal


def _today() -> date:
    return datetime.now(timezone(timedelta(hours=-3))).date()


def _monthly_values(rows: list[Observation], months: tuple[date, ...],
                    code: int) -> dict[date, Decimal]:
    values = {}
    for point in rows:
        if (point.series != code or point.unit != "BRL million"
                or point.date not in months or not point.value.is_finite()
                or point.value < 0 or point.date in values):
            raise DataSourceError(f"SGS {code}: invalid or duplicate monthly observation.")
        values[point.date] = point.value
    missing = [m.isoformat()[:7] for m in months if m not in values]
    if missing:
        raise DataSourceError(f"SGS {code}: missing months {missing}.")
    return values


def _period(
    start: date, end: date, timeout: float,
) -> tuple[tuple[RuralCreditMonth, ...], Decimal, Decimal]:
    dates = tuple(date(y, m, 1) for y in range(start.year, end.year + 1)
                  for m in range(1, 13) if start <= date(y, m, 1) <= end)
    flows = _monthly_values(sgs("rural_credit_pf_originations", start, end, timeout=timeout),
                            dates, 20701)
    stocks = _monthly_values(sgs("rural_credit_pf_balance", start, end, timeout=timeout),
                             dates, 20609)
    months = tuple(RuralCreditMonth(d, flows[d], stocks[d]) for d in dates)
    with localcontext() as ctx:
        ctx.prec = 40
        total = sum(flows.values(), Decimal(0))
    return months, total, stocks[dates[-1]]


def rural_credit_year(year: int, *, timeout: float = 30) -> RuralCreditYear:
    """Return a completed calendar year, summing flows and retaining December stock."""
    if isinstance(year, bool) or not isinstance(year, int) or not 2012 <= year < _today().year:
        raise ValueError("year must be a finished calendar year from 2012 onward.")
    data = _period(date(year, 1, 1), date(year, 12, 31), timeout)
    return RuralCreditYear(year, *data)


def rural_credit_crop_year(start_year: int, *, timeout: float = 30) -> RuralCreditCropYear:
    """Return July through June for a completed period, retaining only June's stock.

    The first full window shared by the two BCB series is July 2011 to
    June 2012. This aggregation does not identify Plano Safra contracts.
    """
    today = _today()
    if (isinstance(start_year, bool) or not isinstance(start_year, int)
            or not 2011 <= start_year < today.year
            or date(start_year + 1, 6, 30) >= today):
        raise ValueError("Use the July year of a completed July-June window from 2011 onward.")
    data = _period(date(start_year, 7, 1), date(start_year + 1, 6, 30), timeout)
    return RuralCreditCropYear(start_year, start_year + 1, *data)


def credit_csv(report: RuralCreditYear | RuralCreditCropYear) -> str:
    """Return a portable CSV of the monthly data, with explicit units and source codes."""
    output = StringIO(newline="")
    writer = csv.writer(output, lineterminator="\n")
    writer.writerow(["month", "originations_sgs_20701_brl_million", "balance_sgs_20609_brl_million"])
    for row in report.months:
        writer.writerow([row.month.isoformat(), format(row.originations_brl_million, "f"),
                         format(row.balance_brl_million, "f")])
    return output.getvalue()
