"""Practical farm metrics with explicit denominators and cost scope."""
from dataclasses import dataclass
from decimal import Decimal, localcontext
from .economics import _amounts, economic_budget, EconomicBudget
from .livestock import FeedlotResult, ARROBA_CARCASS_KG, _integer, _pct

D = Decimal


@dataclass(frozen=True)
class FinishingGain:
    nonpurchase_cost: Decimal
    live_gain_kg_sold_heads: Decimal
    cost_per_live_gain_kg: Decimal | None
    estimated_carcass_gain_arrobas: Decimal | None
    cost_per_estimated_gain_arroba: Decimal | None


def finishing_gain(report: FeedlotResult, initial_carcass_yield_pct=None) -> FinishingGain:
    """Post-purchase costs per gain among SOLD heads, not total purchase cost.

    Includes feed, other daily costs and lot costs for all animals charged
    by the budget, excludes acquisition (including purchases of unsold heads).
    Optional initial carcass yield estimates carcass gain of sold heads;
    it is not measured carcass gain or the cost per arroba sold. A nonpositive
    denominator makes the corresponding cost undefined.
    """
    if not isinstance(report, FeedlotResult):
        raise ValueError("Expected a FeedlotResult.")
    with localcontext() as ctx:
        ctx.prec = 40
        cost = report.feed_cost + report.other_variable_cost + report.other_lot_cost
        gain = report.live_gain_kg_per_sold_head * report.heads_sold
        arrobas = None
        if initial_carcass_yield_pct is not None:
            y = _pct(initial_carcass_yield_pct, "initial_carcass_yield_pct", positive=True)
            initial = report.final_live_weight_kg_per_sold_head - report.live_gain_kg_per_sold_head
            arrobas = ((report.carcass_kg_per_sold_head - initial*y/100)
                       * report.heads_sold/ARROBA_CARCASS_KG)
        return FinishingGain(cost, gain, cost/gain if gain > 0 else None,
                             arrobas, cost/arrobas if arrobas is not None and arrobas > 0 else None)


@dataclass(frozen=True)
class DairyCostDetail:
    days: int
    liters_produced: Decimal
    liters_sold: Decimal
    liters_per_cow_day: Decimal | None
    milk_revenue: Decimal
    other_revenue: Decimal
    operating_costs: tuple[tuple[str, Decimal], ...]
    economics: EconomicBudget
    total_cost_per_produced_liter: Decimal | None
    total_cost_per_sold_liter: Decimal | None
    feed_cost_per_produced_liter: Decimal | None
    coe_break_even_price: Decimal | None
    cot_break_even_price: Decimal | None
    ct_break_even_price: Decimal | None


def dairy_cost_detail(*, days: int, average_lactating_cows, liters_produced,
                      liters_sold, milk_price_per_liter, feed=0, paid_labor=0,
                      animal_health=0, reproduction=0, energy_fuel=0,
                      other_operating=0, depreciation=0,
                      unpaid_management=0, own_resources_opportunity=0,
                      other_revenue=0) -> DairyCostDetail:
    """Period-based dairy COE/COT/CT, one activity, no automatic allocation.

    Include whole-activity costs and revenues once. Other revenues are
    credited only in the break-even milk price and overall result, not in
    cost per liter. Per-liter costs are gross whole-activity ratios; not
    an accounting allocation between milk and other products. COE includes
    paid labor, health, reproduction, energy and other operating charges.
    COT adds depreciation and unpaid management/family labor; CT adds
    opportunity cost of own resources. No taxes, feed rations or prices inferred.
    """
    days = _integer(days, "days", 1)
    if days > 3660:
        raise ValueError("Period cannot exceed 3660 days.")
    values = _amounts(average_lactating_cows, liters_produced, liters_sold,
                      milk_price_per_liter, feed, paid_labor, animal_health,
                      reproduction, energy_fuel, other_operating, depreciation,
                      unpaid_management, own_resources_opportunity, other_revenue)
    if any(x > D("1e12") for x in values):
        raise ValueError("Dairy detail inputs cannot exceed 1e12.")
    cows, produced, sold, price, *costs, dep, management, opportunity, extra = values
    if sold > produced or (produced > 0 and cows == 0):
        raise ValueError("Sold liters cannot exceed produced liters; production requires cows.")
    with localcontext() as ctx:
        ctx.prec = 40
        revenue = sold*price
        coe = sum(costs, D(0))
        # Keep the shared economics module's aggregate monetary limits.
        e = economic_budget(revenue+extra, coe, depreciation=dep,
                            management_remuneration=management,
                            own_fixed_capital_opportunity=opportunity, quantity=sold)
        ratio = lambda n, d: n/d if d else None
        be = lambda cost: ratio(max(D(0),cost-extra),sold)
        return DairyCostDetail(days,produced,sold,ratio(produced,cows*days),revenue,extra,
                               tuple(zip(("feed","paid_labor","animal_health","reproduction",
                                          "energy_fuel","other_operating"),costs)), e,
                               ratio(e.ct,produced),ratio(e.ct,sold),ratio(costs[0],produced),
                               be(e.coe),be(e.cot),be(e.ct))


def contractor_hour_equivalent(price_per_ha, effective_ha_per_hour):
    """Convert a contractor quote per hectare to BRL per own-equivalent hour."""
    price, capacity = _amounts(price_per_ha, effective_ha_per_hour)
    if capacity <= 0:
        raise ValueError("Effective field capacity must be positive.")
    with localcontext() as ctx:
        ctx.prec = 40
        return price*capacity
