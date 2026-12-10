"""Consolidated enterprise budgets and explicit internal-transfer elimination.

Inputs are BRL amounts for a common period, exact to cents. Internal goods
are assumed consumed by the receiving enterprise in that period. Inventories,
capital purchases and biological-asset adjustments must be treated separately.
"""
from dataclasses import dataclass
from decimal import Decimal, localcontext
from itertools import islice
import re
from .finance import _d

D = Decimal
CENT = D("0.01")
MAX_AMOUNT = D("1e15")
MAX_ACTIVITIES = 100
MAX_TRANSFERS = 1000


def _money(value, *, signed=False):
    v = _d(value)
    if v.copy_abs() > MAX_AMOUNT or (not signed and v < 0):
        raise ValueError("Amount outside supported monetary range.")
    with localcontext() as ctx:
        ctx.prec = 40
        rounded = v.quantize(CENT)
    if rounded != v:
        raise ValueError("Use monetary amounts exact to cents.")
    return rounded.copy_abs() if not rounded else rounded


def _code(value):
    if not isinstance(value, str) or not re.fullmatch(r"[A-Za-z][A-Za-z0-9_-]{0,31}", value):
        raise ValueError("Use a short non-identifying activity code.")
    return value


@dataclass(frozen=True)
class CostLayers:
    coe: Decimal
    cot_additions: Decimal = D(0)
    ct_additions: Decimal = D(0)

    def __post_init__(self):
        for k in ("coe", "cot_additions", "ct_additions"):
            object.__setattr__(self, k, _money(getattr(self, k)))


@dataclass(frozen=True)
class Activity:
    code: str
    external_revenue: Decimal
    direct_costs: CostLayers
    allocation_weight: int = 1

    def __post_init__(self):
        _code(self.code)
        object.__setattr__(self, "external_revenue", _money(self.external_revenue))
        if not isinstance(self.direct_costs, CostLayers):
            raise ValueError("Expected CostLayers for direct costs.")
        if (isinstance(self.allocation_weight, bool)
                or not isinstance(self.allocation_weight, int)
                or not 0 <= self.allocation_weight <= 1_000_000_000):
            raise ValueError("Allocation weight must be an integer from 0 to 1 billion.")


@dataclass(frozen=True)
class InternalTransfer:
    supplier: str
    recipient: str
    value: Decimal

    def __post_init__(self):
        _code(self.supplier)
        _code(self.recipient)
        if self.supplier == self.recipient:
            raise ValueError("Internal transfer requires distinct activities.")
        object.__setattr__(self, "value", _money(self.value))


@dataclass(frozen=True)
class ActivityResult:
    code: str
    external_revenue: Decimal
    internal_revenue: Decimal
    internal_input_cost: Decimal
    allocated_coe: Decimal
    allocated_cot_additions: Decimal
    allocated_ct_additions: Decimal
    revenue: Decimal
    coe: Decimal
    cot: Decimal
    ct: Decimal
    gross_margin: Decimal
    net_margin: Decimal
    economic_profit: Decimal


@dataclass(frozen=True)
class WholeFarmResult:
    external_revenue: Decimal
    eliminated_internal_transfers: Decimal
    shared_costs: CostLayers
    allocation_basis: str
    coe: Decimal
    cot: Decimal
    ct: Decimal
    gross_margin: Decimal
    net_margin: Decimal
    economic_profit: Decimal
    economic_margin_pct: Decimal | None
    activities: tuple[ActivityResult, ...]


def _allocate(value, weights):
    """Largest remainder, exact integer cents, ties follow input order."""
    cents = int(value * 100)
    total = sum(weights)
    if not cents:
        return [D("0.00")] * len(weights)
    if not total:
        raise ValueError("Positive shared costs require positive total allocation weight.")
    parts = [divmod(cents * w, total) for w in weights]
    allocated = [q for q, _ in parts]
    remainder = cents - sum(allocated)
    order = sorted(range(len(parts)), key=lambda i: (-parts[i][1], i))
    for i in order[:remainder]:
        allocated[i] += 1
    return [D(x) / 100 for x in allocated]


def consolidate_farm(activities, *, transfers=(), shared_costs=None) -> WholeFarmResult:
    """Consolidate activities; transfer amounts cancel exactly at farm level.

    Allocate each shared layer by user-provided nonnegative integer weights.
    Weights are management assumptions, not a determination of cost causality.
    Direct costs exclude the separately entered internal inputs and shared
    items. Internal transfer prices are not cash receipts or external expenses.
    Transfer value enters the supplying activity revenue and receiving COE
    for internal management analysis only. All transfers must be completely
    consumed in the same period, with no closing inventory or capitalization.
    """
    rows = tuple(islice(activities, MAX_ACTIVITIES + 1))
    links = tuple(islice(transfers, MAX_TRANSFERS + 1))
    if not 1 <= len(rows) <= MAX_ACTIVITIES or not all(isinstance(a, Activity) for a in rows):
        raise ValueError("Provide 1 to 100 Activity records.")
    if len(links) > MAX_TRANSFERS or not all(isinstance(t, InternalTransfer) for t in links):
        raise ValueError("Provide at most 1000 InternalTransfer records.")
    codes = {a.code for a in rows}
    if len(codes) != len(rows):
        raise ValueError("Activity codes must be unique.")
    if shared_costs is None:
        shared_costs = CostLayers(0)
    if not isinstance(shared_costs, CostLayers):
        raise ValueError("Expected CostLayers for shared costs.")
    with localcontext() as ctx:
        ctx.prec = 40
        incoming = dict.fromkeys(codes, D(0))
        outgoing = dict.fromkeys(codes, D(0))
        seen = set()
        for t in links:
            pair = (t.supplier, t.recipient)
            if t.supplier not in codes or t.recipient not in codes or pair in seen:
                raise ValueError("Unknown activity or duplicate transfer pair; aggregate each pair.")
            seen.add(pair)
            outgoing[t.supplier] += t.value
            incoming[t.recipient] += t.value
        weights = [a.allocation_weight for a in rows]
        ac = _allocate(shared_costs.coe, weights)
        ao = _allocate(shared_costs.cot_additions, weights)
        at = _allocate(shared_costs.ct_additions, weights)
        results = []
        for a, sc, so, st in zip(rows, ac, ao, at):
            revenue = a.external_revenue + outgoing[a.code]
            coe = a.direct_costs.coe + incoming[a.code] + sc
            cot = coe + a.direct_costs.cot_additions + so
            ct = cot + a.direct_costs.ct_additions + st
            results.append(ActivityResult(a.code, a.external_revenue, outgoing[a.code],
                                          incoming[a.code], sc, so, st, revenue, coe,
                                          cot, ct, revenue-coe, revenue-cot, revenue-ct))
        external = sum((a.external_revenue for a in rows), D(0))
        eliminated = sum((t.value for t in links), D(0))
        coe = sum((a.direct_costs.coe for a in rows), shared_costs.coe)
        cot = coe + sum((a.direct_costs.cot_additions for a in rows), shared_costs.cot_additions)
        ct = cot + sum((a.direct_costs.ct_additions for a in rows), shared_costs.ct_additions)
        return WholeFarmResult(external, eliminated, shared_costs,
                               "user_integer_weights_largest_remainder_v1",
                               coe, cot, ct, external-coe, external-cot, external-ct,
                               (external-ct)/external*100 if external else None, tuple(results))
