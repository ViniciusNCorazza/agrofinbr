"""Transparent economic cost layers and incremental enterprise decisions.

Independent implementation inspired by public Brazilian cost methodology.
All flows refer to the same activity, currency and period. No default prices,
opportunity rates, bank criteria, taxes or financing are inferred.
"""
from dataclasses import dataclass
from decimal import Decimal, localcontext
from .finance import _nonnegative

D = Decimal
LIMIT = D("1e18")


def _amounts(*values):
    result = _nonnegative(*values)
    if any(v > LIMIT or (v != 0 and v < D("1e-12")) for v in result):
        raise ValueError("Amounts must be zero or between 1e-12 and 1e18.")
    return tuple(D(0) if v == 0 else v for v in result)


def _ratio(n, d, scale=D(1)):
    return n * scale / d if d else None


def straight_line_depreciation(acquisition_value, residual_value, useful_life_years,
                               *, period_years=1) -> Decimal:
    """Straight-line economic depreciation for a period, not a tax schedule.

    The asset is assumed in service throughout the stated period. For an
    already-used asset, supply remaining depreciable base and remaining life.
    Land is not depreciated here. Prorate shared assets outside this helper.
    """
    cost, residual, life, period = _amounts(acquisition_value, residual_value,
                                            useful_life_years, period_years)
    if residual > cost or life <= 0 or not 0 < period <= life:
        raise ValueError("Residual must not exceed value; require 0 < period <= useful life.")
    with localcontext() as ctx:
        ctx.prec = 40
        return (cost - residual) * period / life


def capital_opportunity_cost(average_own_capital, annual_rate_pct, *,
                             period_years=1) -> Decimal:
    """Simple prorated alternative remuneration of average OWN capital.

    No compounding. A user-specified annual rate, not a market quote or
    mandated rate. Use equity excluding financed capital whose charges
    are already counted and excluding land if a rental equivalent is used.
    """
    capital, rate, period = _amounts(average_own_capital, annual_rate_pct, period_years)
    if rate > 1000 or not 0 < period <= 100:
        raise ValueError("Rate must be at most 1000%; period must be in (0, 100] years.")
    with localcontext() as ctx:
        ctx.prec = 40
        return capital * rate * period / 100


@dataclass(frozen=True)
class EconomicBudget:
    revenue: Decimal
    operating_expenses: Decimal
    administrative_expenses: Decimal
    working_capital_interest: Decimal
    depreciation: Decimal
    management_remuneration: Decimal
    own_fixed_capital_opportunity: Decimal
    own_working_capital_opportunity: Decimal
    land_opportunity: Decimal
    coe: Decimal
    cot: Decimal
    ct: Decimal
    gross_margin: Decimal
    net_margin: Decimal
    economic_profit: Decimal
    economic_margin_pct: Decimal | None
    quantity: Decimal | None
    coe_per_unit: Decimal | None
    cot_per_unit: Decimal | None
    ct_per_unit: Decimal | None


def economic_budget(revenue, operating_expenses, *,
                    administrative_expenses=0, working_capital_interest=0,
                    depreciation=0, management_remuneration=0,
                    own_fixed_capital_opportunity=0,
                    own_working_capital_opportunity=0, land_opportunity=0,
                    quantity=None) -> EconomicBudget:
    """COE, COT, CT and associated margins; consistent single-period totals.

    Operating and administrative costs are disjoint. Include working capital
    interest separately only if not already included. Management remuneration
    here is the portion not counted in COE, including imputed family labor if
    applicable. Opportunity costs concern OWN resources only, without counting
    paid rent or financed capital again. For multi-output activities omit
    quantity unless a justified common unit or allocation is available.
    COE margin is not a cash-flow statement (timing, inventory and debt
    principal are not modeled). No tax accounting or credit approval.
    """
    amounts = _amounts(revenue, operating_expenses, administrative_expenses,
                       working_capital_interest, depreciation, management_remuneration,
                       own_fixed_capital_opportunity, own_working_capital_opportunity,
                       land_opportunity)
    rb, op, admin, interest, dep, management, fixed, circulating, land = amounts
    q = None if quantity is None else _amounts(quantity)[0]
    with localcontext() as ctx:
        ctx.prec = 40
        coe = op + admin + interest
        cot = coe + dep + management
        ct = cot + fixed + circulating + land
        profit = rb - ct
        return EconomicBudget(*amounts, coe, cot, ct, rb - coe, rb - cot,
                              profit, _ratio(profit, rb, D(100)), q,
                              _ratio(coe, q), _ratio(cot, q), _ratio(ct, q))


@dataclass(frozen=True)
class PartialBudget:
    added_revenue: Decimal
    reduced_costs: Decimal
    added_costs: Decimal
    lost_revenue: Decimal
    benefits: Decimal
    burdens: Decimal
    incremental_result: Decimal


def partial_budget(added_revenue=0, reduced_costs=0, added_costs=0,
                   lost_revenue=0) -> PartialBudget:
    """Evaluate a change relative to baseline, on a common economic basis.

    Include only changes attributable to the decision. Use the same period
    and currency; include noncash costs if comparing economic results.
    Does not replace multi-period discounted investment analysis.
    """
    a, r, c, l = _amounts(added_revenue, reduced_costs, added_costs, lost_revenue)
    with localcontext() as ctx:
        ctx.prec = 40
        return PartialBudget(a, r, c, l, a + r, c + l, a + r - c - l)
