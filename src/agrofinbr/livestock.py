"""Deterministic livestock production and financial indicators.

No market prices or nutritional prescriptions are embedded. All currency
amounts are BRL, all body weights are live kg unless explicitly carcass kg.
"""
from dataclasses import dataclass
from decimal import Decimal, localcontext
from .finance import _d, _nonnegative

D = Decimal
ARROBA_CARCASS_KG = D(15)


def _integer(value, name, minimum=0):
    if isinstance(value, bool) or not isinstance(value, int) or value < minimum:
        raise ValueError(f"{name} must be an integer >= {minimum}")
    return value


def _pct(value, name, *, positive=False):
    value = _d(value)
    if value < 0 or value > 100 or (positive and value == 0):
        raise ValueError(f"{name} must be within {'(0, 100]' if positive else '[0, 100]'}")
    return value


@dataclass(frozen=True)
class FeedlotResult:
    heads_placed: int
    heads_sold: int
    animal_days: int
    loss_pct: Decimal
    final_live_weight_kg_per_sold_head: Decimal
    live_gain_kg_per_sold_head: Decimal
    average_daily_gain_kg: Decimal
    carcass_kg_per_sold_head: Decimal
    arrobas_sold: Decimal
    purchase_cost: Decimal
    feed_cost: Decimal
    other_variable_cost: Decimal
    other_lot_cost: Decimal
    total_cost: Decimal
    gross_revenue: Decimal
    sale_deductions: Decimal
    net_revenue: Decimal
    operating_result: Decimal
    result_per_placed_head: Decimal
    margin_pct_of_net_revenue: Decimal | None
    cost_per_sold_arroba: Decimal | None
    break_even_gross_price_per_arroba: Decimal | None


def feedlot_budget(*, heads_placed: int, heads_sold: int, days: int,
                   initial_weight_kg, daily_gain_kg, carcass_yield_pct,
                   purchase_price_per_head, feed_cost_per_head_day,
                   other_cost_per_head_day, other_lot_cost,
                   sale_price_per_arroba, sale_deduction_pct=0,
                   animal_days: int | None = None) -> FeedlotResult:
    """Model a single finishing lot with a common entry weight and full-cycle sales.

    Sold animals finish the entire cycle; missing heads have no sale or salvage
    revenue. Use actual cumulative animal-days if known. Otherwise conservatively
    charge daily costs for all placed heads over all days. A carcass arroba is
    15 kg, never 15 kg of live weight. Costs not supplied are not estimated.
    """
    n = _integer(heads_placed, "heads_placed", 1)
    sold = _integer(heads_sold, "heads_sold")
    duration = _integer(days, "days", 1)
    if sold > n:
        raise ValueError("heads_sold cannot exceed heads_placed")
    exposure = n * duration if animal_days is None else _integer(animal_days, "animal_days", 0)
    if not sold * duration <= exposure <= n * duration:
        raise ValueError("animal_days must be between heads_sold*days and heads_placed*days")
    weight, gain, purchase, feed, other, fixed, price = _nonnegative(
        initial_weight_kg, daily_gain_kg, purchase_price_per_head, feed_cost_per_head_day,
        other_cost_per_head_day, other_lot_cost, sale_price_per_arroba)
    if weight <= 0:
        raise ValueError("initial_weight_kg must be positive")
    carcass_yield = _pct(carcass_yield_pct, "carcass_yield_pct", positive=True) / 100
    deduction = _pct(sale_deduction_pct, "sale_deduction_pct") / 100
    with localcontext() as ctx:
        ctx.prec = 40
        total_gain = gain * duration
        final_weight = weight + total_gain
        carcass = final_weight * carcass_yield
        arrobas = carcass * sold / ARROBA_CARCASS_KG
        acquisition = purchase * n
        feed_total, other_total = feed * exposure, other * exposure
        cost = acquisition + feed_total + other_total + fixed
        gross = arrobas * price
        deducted = gross * deduction
        net = gross - deducted
        result = net - cost
        return FeedlotResult(n, sold, exposure, D(n - sold) / n * 100,
                             final_weight, total_gain, gain, carcass, arrobas,
                             acquisition, feed_total, other_total, fixed, cost,
                             gross, deducted, net, result, result / n,
                             result / net * 100 if net else None,
                             cost / arrobas if arrobas else None,
                             cost / (arrobas * (1 - deduction)) if arrobas and deduction < 1 else None)


@dataclass(frozen=True)
class DairyResult:
    days: int
    average_lactating_cows: Decimal
    liters_produced: Decimal
    liters_sold: Decimal
    marketed_pct: Decimal | None
    liters_produced_per_cow_day: Decimal | None
    liters_sold_per_day: Decimal
    milk_revenue: Decimal
    other_revenue: Decimal
    total_revenue: Decimal
    feed_cost: Decimal
    other_cost: Decimal
    fixed_cost: Decimal
    total_cost: Decimal
    operating_result: Decimal
    margin_pct_of_total_revenue: Decimal | None
    cost_per_liter_sold: Decimal | None
    result_per_liter_sold: Decimal | None
    feed_cost_per_liter_sold: Decimal | None
    break_even_milk_price_per_liter: Decimal | None


def dairy_budget(*, days: int, average_lactating_cows, liters_produced,
                 liters_sold, milk_price_per_liter, feed_cost,
                 other_cost, fixed_cost, other_revenue=0) -> DairyResult:
    """Period totals, not daily cost inputs; use average lactating cows.

    Sold milk is a subset of produced milk in the same period, with no
    inventory changes or milk purchases. Other revenue must correspond to
    this same activity and period. Break-even milk price credits other
    revenue and is floored at zero. This is not a complete farm accounting
    methodology unless the supplied categories include every relevant cost.
    """
    duration = _integer(days, "days", 1)
    cows, produced, sold, price, feed, other, fixed, additional = _nonnegative(
        average_lactating_cows, liters_produced, liters_sold, milk_price_per_liter,
        feed_cost, other_cost, fixed_cost, other_revenue)
    if sold > produced:
        raise ValueError("liters_sold cannot exceed liters_produced")
    if produced > 0 and cows == 0:
        raise ValueError("positive production requires positive average_lactating_cows")
    with localcontext() as ctx:
        ctx.prec = 40
        milk_revenue = sold * price
        revenue = milk_revenue + additional
        cost = feed + other + fixed
        result = revenue - cost
        return DairyResult(duration, cows, produced, sold, sold / produced * 100 if produced else None,
                           produced / (cows * duration) if cows else None, sold / duration,
                           milk_revenue, additional, revenue, feed, other, fixed, cost, result,
                           result / revenue * 100 if revenue else None,
                           cost / sold if sold else None, result / sold if sold else None,
                           feed / sold if sold else None, max(D(0), cost - additional) / sold if sold else None)
