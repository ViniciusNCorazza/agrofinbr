"""Conditional farm decisions: illustrative protection, feed budget and benchmarks."""
from dataclasses import dataclass
from decimal import Decimal, localcontext
from itertools import islice
from .finance import _nonnegative, _d
from .regional import RegionalReport

D = Decimal


def _inputs(*values):
    values = _nonnegative(*values)
    if any(v>D("1e9") for v in values):
        raise ValueError("Inputs cannot exceed 1e9.")
    return values


def _pct(x, *, exclusive=False):
    n, = _inputs(x)
    if n>100 or (exclusive and n==100):
        raise ValueError("Percentage outside supported interval.")
    return n


@dataclass(frozen=True)
class InsuranceScenario:
    guaranteed_yield: Decimal
    yield_shortfall: Decimal
    gross_indemnity: Decimal
    indemnity: Decimal
    producer_premium: Decimal
    unprotected_result: Decimal
    protected_result: Decimal
    incremental_result: Decimal
    covered_event: bool | None = None  # Older result objects did not record the assumption.


def yield_insurance(area_ha, expected_yield_per_ha, actual_yield_per_ha,
                    sale_price, costs, coverage_pct, insured_unit_value,
                    maximum_indemnity, fixed_deductible, producer_premium,
                    *, covered_event: bool) -> InsuranceScenario:
    """Single-area hypothetical yield coverage, not a policy calculator.

    Gross loss = positive shortfall from guaranteed yield * area * agreed
    unit value. Fixed deductible is subtracted BEFORE the indemnity cap.
    An uncovered event pays zero. Net premium is an explicit total paid
    by producer. Costs exclude premium. All actual production is assumed
    sold at the stated price. No policy eligibility, subsidy, loss-adjustment
    or claim timing is inferred.
    """
    a,e,y,p,c,v,cap,d,premium=_inputs(area_ha,expected_yield_per_ha,
                                        actual_yield_per_ha,sale_price,costs,
                                        insured_unit_value,maximum_indemnity,
                                        fixed_deductible,producer_premium)
    if a<=0 or e<=0 or not isinstance(covered_event,bool):
        raise ValueError("Positive area and expected yield; explicitly choose covered event.")
    coverage=_pct(coverage_pct)
    with localcontext() as ctx:
        ctx.prec=40
        guaranteed=e*coverage/100
        gap=max(D(0),guaranteed-y)
        gross=gap*a*v if covered_event else D(0)
        indemnity=min(cap,max(D(0),gross-d))
        base=a*y*p-c
        delta=indemnity-premium
        return InsuranceScenario(guaranteed,gap,gross,indemnity,premium,base,base+delta,delta,
                                 covered_event=covered_event)


@dataclass(frozen=True)
class PriceProtection:
    physical_result: Decimal
    futures_net_adjustment: Decimal
    futures_result: Decimal
    put_net_payoff: Decimal
    put_result: Decimal
    protected_quantity: Decimal
    exceeds_actual_sales: bool
    final_basis: Decimal


def price_protection(actual_sold_quantity, spot_price, physical_costs,
                     protected_quantity, futures_entry, futures_exit,
                     put_strike, put_premium_per_unit, futures_fees=0,
                     put_fees=0) -> PriceProtection:
    """Compare separate short futures and long put terminal scenarios.

    All prices/quantities use the same currency and physical unit. Put
    underlying at expiry equals futures_exit. No contract-size rounding,
    daily margin/liquidity path, tax, default, or exercise mechanics.
    Protection quantity is independent of actual sales; an excess is
    flagged, never truncated. No trading or hedge-size recommendation.
    """
    q,s,c,h,f0,f1,k,p,ff,pf=_inputs(actual_sold_quantity,spot_price,physical_costs,
                                       protected_quantity,futures_entry,futures_exit,
                                       put_strike,put_premium_per_unit,futures_fees,put_fees)
    with localcontext() as ctx:
        ctx.prec=40
        base=q*s-c
        future=h*(f0-f1)-ff
        put=h*(max(D(0),k-f1)-p)-pf
        return PriceProtection(base,future,base+future,put,base+put,h,h>q,s-f1)


@dataclass(frozen=True)
class FeedIngredient:
    consumed_as_fed_kg: Decimal
    dry_matter_pct: Decimal
    crude_protein_pct_dm: Decimal
    price_per_as_fed_kg: Decimal
    purchase_loss_pct: Decimal = D(0)


@dataclass(frozen=True)
class FeedLine:
    purchased_kg_per_head_day: Decimal
    dry_matter_kg_per_head_day: Decimal
    crude_protein_kg_per_head_day: Decimal
    cost_per_head_day: Decimal


@dataclass(frozen=True)
class FeedBudget:
    lines: tuple[FeedLine,...]
    animal_days: Decimal
    consumed_as_fed_kg_per_head_day: Decimal
    purchased_as_fed_kg_per_head_day: Decimal
    dry_matter_kg_per_head_day: Decimal
    crude_protein_kg_per_head_day: Decimal
    crude_protein_pct_dm: Decimal | None
    cost_per_head_day: Decimal
    total_purchased_kg: Decimal
    total_feed_cost: Decimal
    feed_cost_per_output_unit: Decimal | None


def feed_budget(ingredients, animal_days, output_units=0) -> FeedBudget:
    """Cost and mass balance of a ration PROVIDED by a user/professional.

    Consumption is as-fed per head-day, CP is percentage of dry matter,
    and purchase loss is the fraction of purchased feed not consumed.
    Cost uses purchased fresh kg. This is not formulation, ration
    suitability, nutrient requirements or a prediction of performance.
    Output (e.g. sold litres) must be separately supplied for the period.
    """
    exposure,output=_inputs(animal_days,output_units)
    if exposure<=0:
        raise ValueError("Animal-days must be positive.")
    data=tuple(islice(ingredients,13))
    if not 1<=len(data)<=12:
        raise ValueError("Provide 1 to 12 ingredients.")
    with localcontext() as ctx:
        ctx.prec=40
        lines=[]
        fresh_total=D(0)
        for x in data:
            if not isinstance(x,FeedIngredient):
                raise ValueError("Expected FeedIngredient.")
            fresh,price=_inputs(x.consumed_as_fed_kg,x.price_per_as_fed_kg)
            dm,cp,loss=(_pct(x.dry_matter_pct),_pct(x.crude_protein_pct_dm),
                        _pct(x.purchase_loss_pct,exclusive=True))
            if fresh>0 and dm==0:
                raise ValueError("Consumed ingredient must have positive dry matter.")
            purchased=fresh/(1-loss/100)
            dry=fresh*dm/100
            lines.append(FeedLine(purchased,dry,dry*cp/100,purchased*price))
            fresh_total+=fresh
        purchased,dry,protein,cost=(sum((getattr(x,k) for x in lines),D(0))
            for k in ("purchased_kg_per_head_day","dry_matter_kg_per_head_day",
                      "crude_protein_kg_per_head_day","cost_per_head_day"))
        return FeedBudget(tuple(lines),exposure,fresh_total,purchased,dry,protein,
                          protein/dry*100 if dry else None,cost,purchased*exposure,
                          cost*exposure,cost*exposure/output if output else None)


@dataclass(frozen=True)
class BenchmarkComparison:
    metric: str
    unit: str
    farm_value: Decimal
    reference_value: Decimal | None
    absolute_difference: Decimal | None
    difference_pct: Decimal | None


def compare_metric(metric, unit, farm_value, reference_value) -> BenchmarkComparison:
    """Descriptive difference only, never a performance grade."""
    if (metric,unit) not in (
        ("yield_kg_per_ha","kg/ha"),("implied_value_brl_per_tonne","BRL/t"),
        ("production_value_brl_per_ha","BRL/ha"),("implied_value_brl_per_litre","BRL/L"),
        ("operating_cost_per_ha","BRL/ha"),("economic_cost_per_unit","BRL/unit")):
        raise ValueError("Unsupported metric/unit.")
    farm,=_inputs(farm_value)
    reference=None if reference_value is None else _inputs(reference_value)[0]
    with localcontext() as ctx:
        ctx.prec=40
        diff=None if reference is None else farm-reference
        return BenchmarkComparison(metric,unit,farm,reference,diff,
                                   diff/reference*100 if reference else None)


def compare_regional_metric(report: RegionalReport, metric, farm_value):
    """Compare against the current-year indicator of an existing IBGE report.

    The caller must align culture, year, unit, physical production/value
    and geographic scope. IBGE production value ratios are proxies, not
    farm-gate quotes, cost or profit benchmarks.
    """
    if not isinstance(report,RegionalReport):
        raise ValueError("Expected a RegionalReport.")
    found=[i for i in report.indicators if i.metric==metric]
    if len(found)!=1:
        raise ValueError("Expected one matching regional indicator.")
    i=found[0]
    return compare_metric(i.metric,i.unit,farm_value,i.current_value)
