"""Illustrative BRL commodity hedge sizing, terminal economics and cash stress.

Not a quote, suitability assessment, guaranteed floor, or order generator.
Inputs are open physical exposure after existing commitments; all amounts
are in BRL and the same commodity unit. Futures and purchased options
are alternative strategies, not combined positions.
"""
from dataclasses import dataclass
from decimal import Decimal, localcontext, ROUND_FLOOR
import re

D = Decimal
CONTRACT_UNITS = {"BGI": 330, "CCM": 450}
LIMIT = D("1e9")


def _decimal(v, signed=False):
    if isinstance(v, bool):
        raise ValueError("Expected decimal value.")
    s = str(v)
    if not re.fullmatch(r"-?[0-9]{1,10}(?:\.[0-9]{1,2})?" if signed else r"[0-9]{1,10}(?:\.[0-9]{1,2})?", s):
        raise ValueError("Use numbers with at most two decimals, without grouping or exponent.")
    n = D(s)
    if n.copy_abs() > LIMIT:
        raise ValueError("Input exceeds 1 billion.")
    return n


@dataclass(frozen=True)
class HedgeResult:
    contract: str
    side: str
    contract_units: int
    contracts: int
    protected_units: Decimal
    coverage_expected_pct: Decimal
    coverage_conservative_pct: Decimal
    coverage_actual_pct: Decimal | None
    unprotected_actual_units: Decimal
    excess_units: Decimal
    spot_price: Decimal
    basis: Decimal
    unhedged_result: Decimal
    futures_adjustment: Decimal
    futures_result: Decimal
    option_gross_payoff: Decimal
    option_premium_total: Decimal
    option_net_payoff: Decimal
    option_result: Decimal
    unhedged_effective_price: Decimal | None
    futures_effective_price: Decimal | None
    option_effective_price: Decimal | None
    target_result: Decimal
    futures_target_gap: Decimal
    option_target_gap: Decimal
    max_option_premium_for_target: Decimal | None
    max_option_premium_vs_unhedged: Decimal | None
    collateral_input_total: Decimal
    adverse_adjustment_stress: Decimal
    futures_cash_stress: Decimal
    option_cash_outlay: Decimal
    futures_cash_shortfall: Decimal
    option_cash_shortfall: Decimal


def hedge_scenario(contract, side, expected, conservative, actual, cover_pct,
                   other_net, future_entry, future_exit, basis, strike,
                   premium, futures_fee, option_fee, collateral, adverse_move,
                   cash_available, target=0):
    """Scenario calculation using BGI (330 @) or CCM (450 60-kg bags).

    expected/conservative/actual are remaining uncommitted physical units.
    conservative <= expected. Contracts=floor(conservative*cover_pct/100 /
    contract_units). No upward rounding. side='sell': short futures / buy
    put; side='buy': long futures / buy call. other_net is receipts less
    all other costs, excluding this physical exposure and hedge; for a
    seller it is often negative total production costs. At settlement,
    physical price = benchmark future_exit + local basis. Fees and margin
    inputs are per contract. Margin is posted collateral, not profit expense;
    adverse_move is a hypothetical unfavorable benchmark movement in BRL/unit.
    Gross futures cash stress adds posted collateral, fees and that adjustment,
    not a broker margin requirement or maximum loss. Option outlay includes
    paid premium and fee, no exercise/position-management funding.
    The target-premium threshold applies only to this terminal scenario.
    """
    if contract not in CONTRACT_UNITS or side not in ("sell", "buy"):
        raise ValueError("Use BGI/CCM and sell/buy.")
    q,c,a,pct,f0,f1,k,p,ff,of,coll,move,cash=map(_decimal,
        (expected,conservative,actual,cover_pct,future_entry,future_exit,strike,
         premium,futures_fee,option_fee,collateral,adverse_move,cash_available))
    other,b,target=(_decimal(v,True) for v in (other_net,basis,target))
    if q<=0 or c>q or pct>100 or f1+b<0:
        raise ValueError("Check positive expected exposure, conservative volume, coverage and spot price.")
    size=CONTRACT_UNITS[contract]
    with localcontext() as ctx:
        ctx.prec=40
        n=int((c*pct/100/size).to_integral_value(rounding=ROUND_FLOOR))
        h=D(n*size)
        spot=f1+b
        sign=D(1 if side=="sell" else -1)
        physical=other+sign*a*spot
        adj=sign*h*(f0-f1)-n*ff
        gross=h*max(D(0),sign*(k-f1))
        paid=h*p
        opt=gross-paid-n*of
        fr,orr=physical+adj,physical+opt
        limit_target=(physical+gross-n*of-target)/h if h else None
        limit_delta=(gross-n*of)/h if h else None
        margin=n*coll
        loss=h*move
        f_cash=margin+loss+n*ff
        o_cash=paid+n*of
        return HedgeResult(contract,side,size,n,h,h*100/q,h*100/c if c else D(0),
                           h*100/a if a else None,max(D(0),a-h),max(D(0),h-a),
                           spot,b,physical,adj,fr,gross,paid,opt,orr,
                           spot if a else None,spot+sign*adj/a if a else None,
                           spot+sign*opt/a if a else None,target,fr-target,orr-target,
                           limit_target if limit_target is not None and limit_target>=0 else None,
                           limit_delta if limit_delta is not None and limit_delta>=0 else None,
                           margin,loss,f_cash,o_cash,max(D(0),f_cash-cash),max(D(0),o_cash-cash))
