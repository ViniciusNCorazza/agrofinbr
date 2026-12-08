"""Practical single-crop season budget with explicit hectare and sales units.

Expected marketed yield, not harvested yield: exclude loss, retained stock
and own consumption before entering yield. All costs refer to the same season.
Costs per hectare are held fixed in the yield sensitivity calculation.
"""
from dataclasses import dataclass
from decimal import Decimal, localcontext
from .economics import _amounts
from .finance import _d

D = Decimal
MAX_INPUT = D("1e9")


def _input(*values):
    out = _amounts(*values)
    if any(v > MAX_INPUT for v in out):
        raise ValueError("Crop inputs must not exceed 1 billion.")
    return out


def _shock(v):
    v = _d(v)
    if not -100 <= v <= 1000:
        raise ValueError("Scenario changes must be between -100 and 1000 percent.")
    return v


def _divide(n,d):
    return n/d if d>0 else None


@dataclass(frozen=True)
class CropCost:
    layer: str
    cost_per_ha: Decimal
    total_cost: Decimal
    cost_per_sold_unit: Decimal | None
    break_even_yield: Decimal | None
    margin_per_ha: Decimal
    margin_total: Decimal


@dataclass(frozen=True)
class CropSeasonResult:
    area_ha: Decimal
    sold_yield_per_ha: Decimal
    unit_price: Decimal
    expected_sales_units: Decimal
    revenue_per_ha: Decimal
    total_revenue: Decimal
    economic_margin_pct: Decimal | None
    coverage: str
    layers: tuple[CropCost, ...]


@dataclass(frozen=True)
class CropSeasonComparison:
    base: CropSeasonResult
    stress: CropSeasonResult
    change_in_economic_result: Decimal


def _season(area,yield_,price,coe,cot_add,ct_add):
    revenue = yield_*price
    costs = (coe,coe+cot_add,coe+cot_add+ct_add)
    layers = tuple(CropCost(name,c,c*area,_divide(c,yield_),_divide(c,price),
                            revenue-c,(revenue-c)*area)
                   for name,c in zip(("COE","COT","CT"),costs))
    coverage = ("below_coe" if revenue<costs[0] else
                "covers_coe_only" if revenue<costs[1] else
                "covers_cot_only" if revenue<costs[2] else
                "covers_ct")
    return CropSeasonResult(area,yield_,price,area*yield_,revenue,area*revenue,
                            _divide((revenue-costs[2])*100,revenue),coverage,layers)


def crop_season(area_ha, sold_yield_per_ha, unit_price, coe_per_ha, *,
                cot_additions_per_ha=0, ct_additions_per_ha=0,
                yield_change_pct=-20, price_change_pct=-10,
                coe_change_pct=10) -> CropSeasonComparison:
    """Calculate cost layers, thresholds and a user-defined adverse scenario.

    Inputs: area in ha, expected marketed units per ha, BRL per unit sold,
    and BRL/ha for COE and successive COT/CT additions (not the full totals).
    For COT additions include depreciation and manager/family remuneration
    not paid in COE. CT additions are opportunity costs of own resources.
    Include all material costs once; zero is an explicit assumption.
    Scenario shocks affect marketed yield, price and COE per ha independently
    and simultaneously; other costs per ha and area stay unchanged. Neither
    the base nor the stress case assumes that expenses shrink with production.
    Break-even yield uses costs per ha held constant at the scenario level;
    for output-linked expenses use a separate model. No market data, taxes,
    subsidies, stocks or financing are inferred.
    """
    area,yield_,price,coe,cot_add,ct_add = _input(
        area_ha,sold_yield_per_ha,unit_price,coe_per_ha,
        cot_additions_per_ha,ct_additions_per_ha)
    if not area:
        raise ValueError("Crop area must be positive.")
    y,p,c = (_shock(v) for v in (yield_change_pct,price_change_pct,coe_change_pct))
    with localcontext() as ctx:
        ctx.prec=40
        base=_season(area,yield_,price,coe,cot_add,ct_add)
        stress=_season(area,yield_*(1+y/100),price*(1+p/100),
                       coe*(1+c/100),cot_add,ct_add)
        return CropSeasonComparison(base,stress,
                                    stress.layers[-1].margin_total-base.layers[-1].margin_total)
