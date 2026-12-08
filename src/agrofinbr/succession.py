"""Illustrative farm-continuity and patrimonial settlement cash planning.

This is a user-defined financial scenario, not a legal inheritance division,
tax estimate, asset valuation or recommendation to transfer property.
"""
from dataclasses import dataclass
from decimal import Decimal, ROUND_HALF_UP, localcontext
from itertools import islice
from .wholefarm import _allocate, _code, _money

D = Decimal
MAX_SHARES = 100
BPS = 10_000


def _bps(value):
    if isinstance(value, bool) or not isinstance(value, int) or not 0 <= value <= BPS:
        raise ValueError("Use integer basis points from 0 to 10000.")
    return value


@dataclass(frozen=True)
class SuccessionShare:
    code: str
    share_bps: int
    cash_bps: int

    def __post_init__(self):
        _code(self.code)
        _bps(self.share_bps)
        _bps(self.cash_bps)


@dataclass(frozen=True)
class SuccessionAllocation:
    share: SuccessionShare
    economic_allocation: Decimal
    cash_settlement: Decimal
    in_kind_equivalent: Decimal


@dataclass(frozen=True)
class SuccessionReport:
    liquid_assets: Decimal
    nonliquid_assets: Decimal
    liabilities: Decimal
    debt_due_now: Decimal
    transfer_costs: Decimal
    minimum_reserve: Decimal
    gross_assets: Decimal
    net_equity_after_costs: Decimal
    allocatable_equity: Decimal
    patrimonial_deficit: Decimal
    cash_settlements: Decimal
    in_kind_equivalent: Decimal
    immediate_cash_uses: Decimal
    cash_after_immediate_uses: Decimal
    reserve_shortfall: Decimal
    allocations: tuple[SuccessionAllocation, ...]


def succession_scenario(liquid_assets, nonliquid_assets, liabilities, *,
                        debt_due_now, transfer_costs, minimum_reserve=0,
                        shares) -> SuccessionReport:
    """Estimate settlement liquidity and hypothetical economic allocations.

    All assets use the same valuation date and currency. Liabilities include
    all debts; debt_due_now is a subset payable in this scenario. Transfer
    costs are a separate user-supplied immediate expense, not taxes estimated
    by this model. The reserve is a liquidity requirement, not a deduction
    from patrimonial equity. Allocations sum to 10000 basis points and each
    cash_bps specifies the cash portion of that person's economic allocation.
    Use generic codes, never names. Assets are not assumed to be sold, and
    no new borrowing or legal entitlements are inferred. A noncash equivalent
    is not a feasible asset assignment or a determination of legal shares.
    """
    liquid, nonliquid, debt, due, costs, reserve = map(
        _money, (liquid_assets, nonliquid_assets, liabilities, debt_due_now,
                 transfer_costs, minimum_reserve))
    if due > debt:
        raise ValueError("Debt due now cannot exceed total liabilities.")
    try:
        items = tuple(islice(shares, MAX_SHARES + 1))
    except TypeError:
        raise ValueError("Expected SuccessionShare records.") from None
    if not 1 <= len(items) <= MAX_SHARES or not all(isinstance(x, SuccessionShare) for x in items):
        raise ValueError("Provide 1 to 100 SuccessionShare records.")
    if len({x.code for x in items}) != len(items) or sum(x.share_bps for x in items) != BPS:
        raise ValueError("Use distinct codes and shares totaling 10000 basis points.")
    with localcontext() as ctx:
        ctx.prec = 40
        assets = liquid + nonliquid
        equity = assets - debt - costs
        distributable = max(D(0), equity)
        amounts = _allocate(distributable, [x.share_bps for x in items])
        rows = []
        for share, value in zip(items, amounts):
            payment = (value * share.cash_bps / BPS).quantize(D(".01"), rounding=ROUND_HALF_UP)
            rows.append(SuccessionAllocation(share, value, payment, value-payment))
        cash = sum((r.cash_settlement for r in rows), D(0))
        in_kind = distributable - cash
        uses = due + costs + cash
        remaining = liquid - uses
        return SuccessionReport(liquid, nonliquid, debt, due, costs, reserve,
                                assets, equity, distributable, max(D(0), -equity),
                                cash, in_kind, uses, remaining,
                                max(D(0), reserve-remaining), tuple(rows))
