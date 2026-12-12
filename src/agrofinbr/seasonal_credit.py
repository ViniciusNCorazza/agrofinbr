"""Illustrative seasonal fixed-rate repayment schedules.

Not a bank quote, CET calculation, regulatory eligibility check or
implementation of a particular credit program. All due dates are relative
months and one disbursement is assumed at month zero.
"""
from dataclasses import dataclass
from decimal import Decimal, localcontext
from .economics import _amounts
from .finance import _nonnegative

D = Decimal


@dataclass(frozen=True)
class SeasonalPayment:
    month: int
    months_since_previous_payment: int
    opening_principal: Decimal
    interest: Decimal
    amortization: Decimal
    payment: Decimal
    closing_principal: Decimal


@dataclass(frozen=True)
class SeasonalCredit:
    principal: Decimal
    annual_effective_rate_pct: Decimal
    first_principal_month: int
    interval_months: int
    principal_installments: int
    grace_interest: str
    total_interest: Decimal
    total_paid: Decimal
    payments: tuple[SeasonalPayment, ...]


def seasonal_credit(principal, annual_effective_rate_pct, first_principal_month: int,
                    interval_months: int, principal_installments: int, *,
                    grace_interest="at_first_payment") -> SeasonalCredit:
    """Equal principal amortization on regular seasonal dates after grace.

    Interest is effective compound interest for elapsed whole months,
    paid at each scheduled payment. During the initial grace period:
    at_first_payment accumulates compound interest until first principal due;
    monthly pays interest at each preceding month, with no amortization.
    After first principal payment, all interest is paid on the next due date.
    No fees, insurance, IOF, indexation, rebates, default, daily accrual,
    or additional drawdowns. Values before rounding to currency cents.
    """
    p, = _amounts(principal)
    # A percentage is not a monetary amount; retain the monetary floor
    # for principal only and accept finite nonnegative rates up to 100%.
    rate, = _nonnegative(annual_effective_rate_pct)
    if not 0 < p <= D("1e12") or rate > 100:
        raise ValueError("Principal > 0 and <= 1e12; annual rate <= 100%.")
    for v,lo,hi in ((first_principal_month,1,60),(interval_months,1,12),
                    (principal_installments,1,120)):
        if isinstance(v,bool) or not isinstance(v,int) or not lo<=v<=hi:
            raise ValueError("Invalid integer schedule parameters.")
    if interval_months not in (1,3,6,12):
        raise ValueError("Interval must be 1, 3, 6 or 12 months.")
    if first_principal_month+(principal_installments-1)*interval_months>600:
        raise ValueError("Schedule cannot exceed 600 months.")
    if grace_interest not in ("at_first_payment","monthly"):
        raise ValueError("Invalid grace interest mode.")
    with localcontext() as ctx:
        ctx.prec=40
        fraction = rate/100
        previous=0
        rows=[]
        def growth(elapsed):
            # Compute each distinct compound factor once. Guard the subtraction
            # at very small rates, without expanding the context indefinitely.
            if fraction < D("1e-42"):
                return fraction * elapsed / 12
            with localcontext() as work:
                work.prec = 60 + max(0, -fraction.adjusted())
                return (1 + fraction) ** (D(elapsed) / 12) - 1

        if grace_interest == "monthly":
            monthly_interest = p * growth(1)
            for month in range(1, first_principal_month):
                rows.append(SeasonalPayment(month, 1, p, monthly_interest, D(0),
                                            monthly_interest, p))
                previous = month
        n = principal_installments
        initial = growth(first_principal_month - previous)
        regular = growth(interval_months)
        amort = p / n
        for idx in range(n):
            month = first_principal_month + idx * interval_months
            remaining = n - idx
            opening = p * remaining / n
            closing = p * (remaining - 1) / n
            factor = initial if idx == 0 else regular
            # Divide last so that 1/n rounding cannot move a half-cent tie.
            interest = p * remaining * factor / n
            payment = p * (1 + remaining * factor) / n
            rows.append(SeasonalPayment(month, month - previous, opening, interest,
                                        amort, payment, closing))
            previous = month
        # Later opening balances sum to principal * (n - 1) / 2.
        total_interest = p * (initial + regular * (n - 1) / 2)
        if grace_interest == "monthly":
            total_interest += monthly_interest * (first_principal_month - 1)
        return SeasonalCredit(p,rate,first_principal_month,interval_months,
                              principal_installments,grace_interest,total_interest,
                              p+total_interest,tuple(rows))
