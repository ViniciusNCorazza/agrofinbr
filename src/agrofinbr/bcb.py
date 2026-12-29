"""Banco Central do Brasil SGS time series."""
from dataclasses import dataclass
from datetime import date, datetime, timedelta
from decimal import Decimal, InvalidOperation
import re
from urllib.parse import urlencode
from .http import get_json, DataSourceError

SERIES = {
    "selic_meta": (432, "% a.a."),
    "ipca": (433, "% a.m."),
    "usd_brl": (1, "BRL/USD"),
    "rural_credit_pf_originations": (20701, "BRL million"),
    "rural_credit_pf_balance": (20609, "BRL million"),
}

@dataclass(frozen=True)
class Observation:
    date: date
    value: Decimal
    series: int
    unit: str | None

def _as_date(value):
    if isinstance(value, datetime):
        return value.date()
    return value if isinstance(value, date) else date.fromisoformat(value)

def sgs(series: int | str, start: date | str, end: date | str, *, timeout: float = 30) -> list[Observation]:
    """Fetch an inclusive date range; use bounded calendar-year windows for daily series."""
    if isinstance(series, str) and series in SERIES:
        code, unit = SERIES[series]
    else:
        if isinstance(series, bool) or not str(series).isascii() or not str(series).isdigit() or len(str(series)) > 10 or int(series) < 1:
            raise ValueError("Use a positive SGS series code or a known alias.")
        code = int(series)
        unit = next((u for c, u in SERIES.values() if c == code), None)
    start, end = _as_date(start), _as_date(end)
    if start > end:
        raise ValueError("start must not be after end")
    if end.year - start.year >= 100:
        raise ValueError("Request at most 100 calendar years per call.")
    points = {}
    current = start
    while current <= end:
        last = min(date(min(current.year + 9, 9999), 12, 31), end)
        query = urlencode({"formato": "json", "dataInicial": current.strftime("%d/%m/%Y"), "dataFinal": last.strftime("%d/%m/%Y")})
        raw = get_json(f"https://api.bcb.gov.br/dados/serie/bcdata.sgs.{code}/dados?{query}", timeout)
        if not isinstance(raw, list):
            raise DataSourceError("Unexpected SGS response; check the series code and interval.")
        for row in raw:
            try:
                if not isinstance(row, dict) or not isinstance(row.get("data"), str) or not isinstance(row.get("valor"), str):
                    raise ValueError("Unexpected SGS field types.")
                d = datetime.strptime(row["data"], "%d/%m/%Y").date()
                if code in (20701, 20609):
                    # Nominal monthly credit in BRL millions. Keep two spare
                    # digits for summing twelve flows at precision 40. Reject
                    # exponents before expansion in a CSV or JSON report.
                    if (d.day != 1 or d in points
                            or not re.fullmatch(r"[0-9]{1,26}(?:\.[0-9]{1,12})?", row["valor"])):
                        raise ValueError("Invalid monthly credit data.")
                v = Decimal(row["valor"])
                if not v.is_finite() or not current <= d <= last:
                    raise ValueError("invalid observation")
            except (KeyError, TypeError, ValueError, InvalidOperation) as exc:
                raise DataSourceError("Unexpected SGS observation.") from exc
            if d in points and points[d].value != v:
                raise DataSourceError("Conflicting values for the same SGS date.")
            points[d] = Observation(d, v, code, unit)
        if last == end:
            break
        current = last + timedelta(days=1)
    return sorted(points.values(), key=lambda x: x.date)
