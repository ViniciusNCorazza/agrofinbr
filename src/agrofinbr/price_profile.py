"""Descriptive historical price statistics for independently identified series.

No forecasts, trading signals, inferred observations or annualized volatility.
The last observed date anchors the optional calendar-day lookback.
"""
from dataclasses import dataclass
from decimal import Decimal, localcontext

from .market import summarize_market, _date

D = Decimal


@dataclass(frozen=True)
class PriceProfile:
    product: str
    market: str
    unit: str
    kind: str
    frequency: str
    source: str
    first_date: str
    latest_date: str
    observations: int
    last_price: Decimal
    rank_pct: Decimal | None
    p10: Decimal | None
    median: Decimal | None
    p90: Decimal | None
    mean_last_12: Decimal | None
    current_drawdown_pct: Decimal | None
    maximum_drawdown_pct: Decimal | None
    observed_return_count: int
    observed_return_sd_pct: Decimal | None


def _quantile(ordered, q):
    """Linear interpolation between order statistics (position (n-1)*q)."""
    position = D(len(ordered) - 1) * q
    lo = int(position)
    weight = position - lo
    hi = min(lo + 1, len(ordered) - 1)
    return ordered[lo] + weight * (ordered[hi] - ordered[lo])


def _one(row, days):
    product, market, unit, kind, frequency, source, raw = row
    points = sorted((_date(day), D(price)) for day, price in raw)
    if days:
        # Date arithmetic bounded by the schema's minimum date, avoiding
        # underflow for extremely long user-selected windows.
        end = points[-1][0]
        points = [(d, p) for d, p in points if (end - d).days <= days]
    values = [p for _, p in points]
    last = values[-1]
    n = len(values)
    rank = low = median = high = current = worst = None
    average12 = None
    # Price location and observed drawdown need at least two observations.
    # A constant series is valid (midrank 50%; zero drawdown).
    if n >= 2:
        ordered = sorted(values)
        less = sum(p < last for p in values)
        equal = sum(p == last for p in values)
        rank = (D(less) + D(equal) / 2) * 100 / n
        low, median, high = (_quantile(ordered, q) for q in (D(".1"), D(".5"), D(".9")))
        peak = values[0]
        worst = D(0)
        for p in values:
            peak = max(peak, p)
            current = (peak - p) / peak * 100
            worst = max(worst, current)
    if n >= 12:
        average12 = sum(values[-12:], D(0)) / 12
    # Simple adjacent-observation returns, not returns per calendar day.
    # Do not cross large gaps. Daily data may omit weekends or holidays.
    # Irregular series lack a defensible gap limit: omit this statistic.
    limit = {"daily": 4, "weekly": 9, "monthly": 35, "annual": 370, "irregular": 0}[frequency]
    returns = [(b / a - 1) * 100 for (da, a), (db, b) in zip(points, points[1:])
               if 0 < (db - da).days <= limit]
    sd = None
    if len(returns) >= 2:
        mean = sum(returns, D(0)) / len(returns)
        sd = (sum(((r - mean) ** 2 for r in returns), D(0)) / (len(returns) - 1)).sqrt()
    return PriceProfile(product, market, unit, kind, frequency, source,
                        points[0][0].isoformat(), points[-1][0].isoformat(), n,
                        last, rank, low, median, high, average12, current, worst,
                        len(returns), sd)


def historical_price_profiles(data, *, as_of=None, days=0):
    """Profile each validated series, preserving its identity and currency.

    days=0 includes all observations. Otherwise include dates within days of
    that series' latest observation, inclusive (not relative to today's date).
    The empirical percentile rank is the midrank including the last observation.
    Returns are never annualized; do not compare dispersions across frequencies.
    """
    if type(days) is not int or not 0 <= days <= 36500:
        raise ValueError("days must be an integer from 0 to 36500")
    summarize_market(data, as_of=as_of)
    with localcontext() as ctx:
        ctx.prec = 40
        return tuple(_one(row, days) for row in data[1])
