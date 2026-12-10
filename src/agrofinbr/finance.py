"""Deterministic calculations; monetary amounts use Decimal, no hidden rounding."""
from dataclasses import dataclass
from decimal import Decimal, InvalidOperation, localcontext


def _d(value) -> Decimal:
    try:
        out = Decimal(str(value))
    except (InvalidOperation, ValueError) as exc:
        raise ValueError("Expected a finite number.") from exc
    if not out.is_finite():
        raise ValueError("Expected a finite number.")
    return out


def _nonnegative(*values):
    out = tuple(_d(v) for v in values)
    if any(v < 0 for v in out):
        raise ValueError("Amounts cannot be negative.")
    return out

@dataclass(frozen=True)
class FarmBudget:
    revenue: Decimal
    total_cost: Decimal
    operating_result: Decimal
    margin_pct: Decimal | None
    break_even_price: Decimal | None
    break_even_quantity: Decimal | None


def farm_budget(quantity, price, variable_cost_per_unit, fixed_cost) -> FarmBudget:
    """Single-product scenario: inputs must use a consistent unit (e.g. kg or sacas)."""
    q, p, v, f = _nonnegative(quantity, price, variable_cost_per_unit, fixed_cost)
    with localcontext() as ctx:
        ctx.prec = 40
        revenue = q * p
        cost = f + q * v
        result = revenue - cost
        return FarmBudget(revenue, cost, result, result / revenue * 100 if revenue else None,
                          cost / q if q else None, f / (p - v) if p > v else None)


def productivity(production_kg, area_ha) -> Decimal:
    """kg/ha; no automatic conversion from tons or bags."""
    prod, area = _nonnegative(production_kg, area_ha)
    if area == 0:
        raise ValueError("Area must be greater than zero.")
    with localcontext() as ctx:
        ctx.prec = 40
        return prod / area


def loan_payment(principal, monthly_rate_pct, months: int) -> Decimal:
    """Fixed-payment Price system; excludes IOF, insurance, fees and grace periods."""
    p, r = _nonnegative(principal, monthly_rate_pct)
    if isinstance(months, bool) or not isinstance(months, int) or months < 1:
        raise ValueError("months must be a positive integer")
    with localcontext() as ctx:
        ctx.prec = 40
        if r == 0:
            return p / months
        rate = r / 100
        # Avoid cancellation when 1 + rate is nearly indistinguishable from 1.
        # Below this threshold the correction is smaller than working precision.
        if rate * months < Decimal("1e-40"):
            return +(p / months)
        ctx.prec = 40 + max(0, -rate.adjusted())
        result = p * rate / (1 - (1 + rate) ** (-months))
        ctx.prec = 40
        return +result


def real_return(nominal_pct, inflation_pct) -> Decimal:
    """Fisher equation; both percentages must cover the same period."""
    nominal, inflation = _d(nominal_pct), _d(inflation_pct)
    if inflation <= -100 or nominal < -100:
        raise ValueError("Invalid percentage return or inflation.")
    # Algebraically equivalent Fisher formula without subtracting a
    # rounded value close to one. Keep the difference of small rates.
    with localcontext() as ctx:
        ctx.prec = 40
        return (nominal - inflation) * 100 / (Decimal(100) + inflation)


def compound_return(period_rates_pct) -> Decimal:
    """Compound a sequence of period percentage changes (e.g. monthly IPCA)."""
    if isinstance(period_rates_pct, (str, bytes)):
        raise ValueError("Use an iterable of period percentage changes.")
    # Accumulate excess return directly to avoid (1 + g) - 1 cancellation
    # on small rates while staying invariant to ambient Decimal precision.
    with localcontext() as ctx:
        ctx.prec = 40
        acc = Decimal(0)
        total_loss = False
        for rate in period_rates_pct:
            r = _d(rate)
            if r < -100:
                raise ValueError("Percentage change cannot be less than -100%.")
            # A zero growth factor is absorbing. Keep validating later
            # rates, but never recover a zero base through cancellation.
            if r == -100:
                total_loss = True
                acc = Decimal(-1)
            elif not total_loss:
                g = r / 100
                acc = acc + g + acc * g
        return acc * 100
