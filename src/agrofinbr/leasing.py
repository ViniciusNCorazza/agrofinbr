"""Single-period land-use payment comparison, not contract or legal advice."""
from dataclasses import dataclass
from decimal import Decimal, localcontext
from itertools import islice
from .economics import _amounts
from .wholefarm import _code

D = Decimal


@dataclass(frozen=True)
class LandPayment:
    code: str
    kind: str
    amount: Decimal

    def __post_init__(self):
        _code(self.code)
        if self.kind not in ("cash", "product_units", "revenue_share"):
            raise ValueError("Use cash, product_units or revenue_share.")
        value = _amounts(self.amount)[0]
        if self.kind == "revenue_share" and value > 100:
            raise ValueError("Revenue share must be between zero and 100 percent.")
        object.__setattr__(self, "amount", value)


@dataclass(frozen=True)
class LandPaymentResult:
    offer: LandPayment
    payment_per_ha: Decimal
    total_payment: Decimal
    tenant_result_per_ha: Decimal
    total_tenant_result: Decimal
    meets_target: bool
    break_even_yield: Decimal | None


@dataclass(frozen=True)
class LandUseReport:
    area_ha: Decimal
    yield_per_ha: Decimal
    unit_price: Decimal
    nonland_cost_per_ha: Decimal
    target_per_ha: Decimal
    revenue_per_ha: Decimal
    available_for_land_per_ha: Decimal
    max_payment_per_ha: Decimal | None
    max_product_units_per_ha: Decimal | None
    max_revenue_share_pct: Decimal | None
    offers: tuple[LandPaymentResult, ...]


def compare_land_payments(area_ha, yield_per_ha, unit_price, nonland_cost_per_ha,
                          *, target_per_ha=0, offers=()) -> LandUseReport:
    """Compare economic payment structures from the operator's perspective.

    Cash amount is BRL/ha, product_units is units/ha valued at the scenario
    sale price (an economic equivalent only), revenue_share is a percentage
    of gross revenue. Operator pays all nonland costs; no cost sharing.
    Supply consistent crop units, annual or other common period, and all
    relevant nonland costs without rent or own-land opportunity cost.
    Target is a nonnegative required result AFTER those costs and payment.
    No legal form, settlement mechanics, taxes, inflation, or contract
    enforceability are inferred. No land rental market prices are supplied.
    """
    area, quantity, price, cost, target = _amounts(
        area_ha, yield_per_ha, unit_price, nonland_cost_per_ha, target_per_ha)
    if area <= 0:
        raise ValueError("Area must be positive.")
    try:
        options = tuple(islice(offers, 101))
    except TypeError:
        raise ValueError("Expected LandPayment offers.") from None
    if len(options) > 100 or not all(isinstance(x, LandPayment) for x in options):
        raise ValueError("Provide at most 100 LandPayment offers.")
    if len({x.code for x in options}) != len(options):
        raise ValueError("Offer codes must be unique.")
    with localcontext() as ctx:
        ctx.prec = 40
        revenue = quantity * price
        available = revenue - cost - target
        maximum = available if available >= 0 else None
        rows = []
        for offer in options:
            a = offer.amount
            if offer.kind == "cash":
                payment = a
                break_even = (cost + a)/price if price else None
            elif offer.kind == "product_units":
                payment = a*price
                break_even = cost/price + a if price else None
            else:
                share = a/100
                payment = revenue*share
                net_price = price*(1-share)
                break_even = cost/net_price if net_price else None
            result = revenue-cost-payment
            rows.append(LandPaymentResult(offer,payment,payment*area,result,
                                          result*area,result>=target,break_even))
        return LandUseReport(area,quantity,price,cost,target,revenue,available,maximum,
                             maximum/price if maximum is not None and price else None,
                             maximum/revenue*100 if maximum is not None and revenue else None,
                             tuple(rows))
