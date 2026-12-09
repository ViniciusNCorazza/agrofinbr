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
        def interest(balance,elapsed):
            if not fraction:
                return D(0)
            # At extremely small rates the first-order term is accurate
            # to working precision, even for the maximum grace of 60 months.
            if fraction < D("1e-42"):
                return balance*fraction*elapsed/12
            # Guard digits prevent cancellation when subtracting 1 from
            # a compound growth factor extremely close to 1.
            with localcontext() as work:
                work.prec = 40 + max(0, -fraction.adjusted())
                growth = (1+fraction)**(D(elapsed)/12)-1
                result = balance*growth
            return +result
        if grace_interest=="monthly":
            for month in range(1,first_principal_month):
                i=interest(p,1)
                rows.append(SeasonalPayment(month,1,p,i,D(0),i,p))
                previous=month
        for idx in range(principal_installments):
            month=first_principal_month+idx*interval_months
            opening=p*D(principal_installments-idx)/principal_installments
            closing=p*D(principal_installments-idx-1)/principal_installments
            amort=opening-closing
            elapsed=month-previous
            i=interest(opening,elapsed)
            rows.append(SeasonalPayment(month,elapsed,opening,i,amort,i+amort,closing))
            previous=month
        total_interest=sum((r.interest for r in rows),D(0))
        return SeasonalCredit(p,rate,first_principal_month,interval_months,
                              principal_installments,grace_interest,total_interest,
                              p+total_interest,tuple(rows))
