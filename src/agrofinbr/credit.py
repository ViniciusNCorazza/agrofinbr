"""Monthly BCB statistics of directed rural credit to individuals (PF).

Amounts are nominal BRL millions. These series do not cover all rural
credit operations. Originations are flows; portfolio balances are stocks.
"""
from calendar import monthrange
import csv
import re
from dataclasses import dataclass
from datetime import date, datetime, timedelta, timezone
from decimal import Decimal, localcontext
from io import StringIO

from .bcb import Observation, sgs
from .http import DataSourceError

MAX_CREDIT_CSV_BYTES = 131_072
_CREDIT_COLUMNS = ("month", "originations_sgs_20701_brl_million", "balance_sgs_20609_brl_million")
_CREDIT_NUMBER = re.compile(r"[0-9]{1,26}(?:\.[0-9]{1,12})?")
_FIRST_FLOW = date(2011, 3, 1)
_FIRST_BALANCE = date(2007, 3, 1)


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


@dataclass(frozen=True)
class RuralCreditWindow:
    """Nominal BRL millions. None denotes an unavailable comparison."""
    end_year: int
    end_month: int
    months: tuple[RuralCreditMonth, ...]
    total_originations_brl_million: Decimal
    closing_balance_brl_million: Decimal
    previous_originations_brl_million: Decimal | None = None
    previous_balance_brl_million: Decimal | None = None
    source: str = "manual"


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


def _shift_month(month: date, offset: int) -> date:
    year, index = divmod(month.year * 12 + month.month - 1 + offset, 12)
    return date(year, index + 1, 1)


def _window_dates(end_year: int, end_month: int) -> tuple[date, ...]:
    """Previous and current twelve-month periods, oldest first."""
    if type(end_year) is not int or type(end_month) is not int or not (
            2012 <= end_year <= 9999 and 1 <= end_month <= 12):
        raise ValueError("Use an integer year and month.")
    last = date(end_year, end_month, 1)
    if _shift_month(last, -11) < _FIRST_FLOW or last >= _today().replace(day=1):
        raise ValueError("Use a completed month from February 2012 onward.")
    return tuple(_shift_month(last, i) for i in range(-23, 1))


def _window(dates: tuple[date, ...], flows: dict[date, Decimal],
            balances: dict[date, Decimal], *, source: str) -> RuralCreditWindow:
    current = dates[12:]
    for d in current:
        if d not in flows or d not in balances:
            raise ValueError(f"Missing monthly credit data for {d:%Y-%m}.")
    months = tuple(RuralCreditMonth(d, flows[d], balances[d]) for d in current)
    with localcontext() as ctx:
        ctx.prec = 40
        total = sum(flows[d] for d in current)
        prior = sum(flows[d] for d in dates[:12]) if all(d in flows for d in dates[:12]) else None
    end = current[-1]
    return RuralCreditWindow(end.year, end.month, months, total, balances[end],
                             prior, balances.get(dates[11]), source)


def rural_credit_window(end_year: int, end_month: int, *, timeout: float = 30) -> RuralCreditWindow:
    """Fetch 12 complete months through the requested month and available comparisons.

    A previous flow needs another complete 12 months. A previous balance
    needs only the closing observation for the same month one year earlier.
    """
    dates = _window_dates(end_year, end_month)
    end = dates[-1].replace(day=monthrange(end_year, end_month)[1])
    flow_dates = dates if dates[0] >= _FIRST_FLOW else dates[12:]
    flows = _monthly_values(sgs("rural_credit_pf_originations", flow_dates[0], end, timeout=timeout),
                            flow_dates, 20701)
    stocks = _monthly_values(sgs("rural_credit_pf_balance", dates[11], end, timeout=timeout),
                             dates[11:], 20609)
    return _window(dates, flows, stocks, source="sgs")


def read_credit_window(text: str, end_year: int, end_month: int) -> RuralCreditWindow:
    """Read a monthly Panel or credit_csv export, without files or network.

    Require 12–1,200 consecutive months in ascending order. The monthly
    balance series starts in March 2007. The originations cell must be
    empty before March 2011 and numeric from then on. Validate every row.
    """
    dates = _window_dates(end_year, end_month)
    if (not isinstance(text, str) or len(text) > MAX_CREDIT_CSV_BYTES
            or len(text.encode("utf-8")) > MAX_CREDIT_CSV_BYTES):
        raise ValueError("Expected a credit CSV of at most 128 KiB.")
    text = text.removeprefix("\ufeff").replace("\r\n", "\n")
    if "\r" in text or "\x00" in text:
        raise ValueError("Invalid credit CSV line endings or control characters.")
    reader = csv.reader(StringIO(text), strict=True)
    flows, balances = {}, {}
    previous = None
    current = _today().replace(day=1)
    try:
        if tuple(next(reader, ())) != _CREDIT_COLUMNS:
            raise ValueError("Expected the BCB 20701 and 20609 CSV header in BRL millions.")
        for i, row in enumerate(reader, 1):
            if i > 1200 or len(row) != 3 or not re.fullmatch(r"[0-9]{4}-[0-9]{2}(?:-01)?", row[0]):
                raise ValueError(f"Invalid credit CSV row {i} or too many months.")
            d = date.fromisoformat(row[0][:7] + "-01")
            if not _FIRST_BALANCE <= d < current or (previous and d != _shift_month(previous, 1)):
                raise ValueError(f"Expected consecutive, completed months at credit CSV row {i}.")
            _, flow, balance = row
            valid_flow = flow == "" if d < _FIRST_FLOW else _CREDIT_NUMBER.fullmatch(flow)
            if not valid_flow or not _CREDIT_NUMBER.fullmatch(balance):
                raise ValueError(f"Invalid credit data for {d:%Y-%m}.")
            if flow:
                flows[d] = Decimal(flow)
            balances[d] = Decimal(balance)
            previous = d
    except csv.Error:
        raise ValueError("Malformed credit CSV.") from None
    return _window(dates, flows, balances, source="csv")


def credit_csv(report: RuralCreditYear | RuralCreditCropYear | RuralCreditWindow) -> str:
    """Return a portable CSV of the monthly data, with explicit units and source codes."""
    output = StringIO(newline="")
    writer = csv.writer(output, lineterminator="\n")
    writer.writerow(_CREDIT_COLUMNS)
    for row in report.months:
        writer.writerow([row.month.isoformat(), format(row.originations_brl_million, "f"),
                         format(row.balance_brl_million, "f")])
    return output.getvalue()
