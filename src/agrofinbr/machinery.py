"""Annual machinery ownership and custom-hire comparison.

Original, simplified economic model. Compare equivalent work and service
quality; no implicit financing, tax savings, depreciation schedule or rates.
"""
from dataclasses import dataclass
from decimal import Decimal, localcontext
from .economics import _amounts, straight_line_depreciation

D = Decimal


@dataclass(frozen=True)
class FieldCapacity:
    theoretical_ha_per_hour: Decimal
    effective_ha_per_hour: Decimal
    required_hours: Decimal


def field_capacity(width_m, speed_kmh, field_efficiency_pct, area_ha) -> FieldCapacity:
    """Metric field capacity for one operation; area may be zero."""
    width, speed, eff, area = _amounts(width_m,speed_kmh,field_efficiency_pct,area_ha)
    if width <= 0 or speed <= 0 or not 0 < eff <= 100:
        raise ValueError("Width and speed must be positive; efficiency in (0,100].")
    with localcontext() as ctx:
        ctx.prec = 40
        theoretical = width*speed/10
        effective = theoretical*eff/100
        return FieldCapacity(theoretical,effective,area/effective)


@dataclass(frozen=True)
class MachineryComparison:
    annual_hours: Decimal
    maximum_own_hours: Decimal | None
    ownership_feasible_by_hours: bool | None
    annual_depreciation: Decimal
    average_machine_capital: Decimal
    annual_capital_cost: Decimal
    annual_other_fixed_costs: Decimal
    ownership_fixed_cost: Decimal
    fuel_per_hour: Decimal
    other_operating_cost_per_hour: Decimal
    ownership_variable_per_hour: Decimal
    ownership_annual_cost: Decimal
    ownership_cost_per_hour: Decimal | None
    custom_fixed_cost: Decimal
    custom_cost_per_hour: Decimal
    custom_annual_cost: Decimal
    difference_owned_minus_custom: Decimal
    equal_cost_hours: Decimal | None
    identical_cost_curves: bool


def compare_machinery(current_value, residual_value, remaining_life_years,
                      annual_capital_rate_pct, annual_hours, *,
                      annual_other_fixed_costs=0, fuel_litres_per_hour=0,
                      fuel_price_per_litre=0, repairs_per_hour=0,
                      lubricants_per_hour=0, labor_per_hour=0,
                      other_operating_per_hour=0, custom_cost_per_hour,
                      custom_fixed_cost=0, maximum_own_hours=None) -> MachineryComparison:
    """Compare full annual economic ownership with equivalent outsourced work.

    Value is the acquisition price for a proposed purchase, current market
    value for an existing machine. Residual is an estimate at the end of
    the remaining economic life. Straight-line depreciation plus simple
    cost of average total machine capital, using a user-selected blended
    capital rate, is an economic approximation. Do not add loan interest
    again. Other annual fixed costs include insurance, storage and relevant
    taxes; hourly costs include fuel, maintenance and labor. Use equivalent
    output and all outsourced charges, including mobilization if applicable.

    Hours are a common work-equivalent basis, not necessarily contractor
    clock hours. The optional own-capacity limit is a separate feasibility
    check; theoretical equal-cost hours outside that limit remain reported.
    Equal-cost hours can be absent (no nonnegative crossing) or zero.
    The identical-cost flag distinguishes equal curves from no crossing.
    There is no purchase recommendation or analysis of cash availability.
    """
    value,residual,life,rate,hours,fixed,burn,price,repairs,lubricants,labor,other,hire,hire_fixed = _amounts(
        current_value,residual_value,remaining_life_years,annual_capital_rate_pct,
        annual_hours,annual_other_fixed_costs,fuel_litres_per_hour,fuel_price_per_litre,
        repairs_per_hour,lubricants_per_hour,labor_per_hour,other_operating_per_hour,
        custom_cost_per_hour,custom_fixed_cost)
    if not 1 <= life <= 100:
        raise ValueError("Remaining economic life must be from 1 to 100 years.")
    if rate > 1000:
        raise ValueError("Annual capital rate must be at most 1000%.")
    cap = None if maximum_own_hours is None else _amounts(maximum_own_hours)[0]
    with localcontext() as ctx:
        ctx.prec = 40
        depreciation = straight_line_depreciation(value,residual,life)
        average_capital = (value+residual)/2
        capital = average_capital*rate/100
        owned_fixed = depreciation+capital+fixed
        fuel = burn*price
        other_variable = repairs+lubricants+labor+other
        variable = fuel+other_variable
        owned = owned_fixed+hours*variable
        hired = hire_fixed+hours*hire
        denominator = hire-variable
        crossing = (owned_fixed-hire_fixed)/denominator if denominator else None
        if crossing is not None and crossing<0:
            crossing = None
        return MachineryComparison(hours,cap,hours<=cap if cap is not None else None,
                                   depreciation,average_capital,capital,fixed,owned_fixed,
                                   fuel,other_variable,variable,owned,owned/hours if hours else None,
                                   hire_fixed,hire,hired,owned-hired,crossing,
                                   denominator==0 and owned_fixed==hire_fixed)
