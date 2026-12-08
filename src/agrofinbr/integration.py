"""Compose explicitly timed cash budgets; never infer cash from profit.

Components use the existing strict twelve-month CSV format. Replacement
of a column group is idempotent and rejects values in other columns.
"""
from dataclasses import dataclass
from decimal import Decimal, ROUND_HALF_UP, localcontext
from .finance import _d
from .budget_io import FIELDS, MAX_CSV_AMOUNT, budget_csv
from .cashflow import CashMonth, _months
from .seasonal_credit import SeasonalCredit

D = Decimal
CENT = D(".01")


def _cent(value, *, round_input=False):
    v = _d(value)
    if not 0 <= v <= MAX_CSV_AMOUNT:
        raise ValueError("Cash amount outside CSV limits.")
    with localcontext() as ctx:
        ctx.prec = 40
        q = v.quantize(CENT, rounding=ROUND_HALF_UP)
        if not round_input and q != v:
            raise ValueError("Cash inputs must be exact to cents.")
        return q


def _month(v):
    if isinstance(v, bool) or not isinstance(v, int) or not 1 <= v <= 12:
        raise ValueError("Month must be an integer from 1 to 12.")
    return v


def crop_cash_budget(receipts, operating_payments, receipt_month: int,
                     first_cost_month: int, last_cost_month: int) -> tuple[CashMonth, ...]:
    """One receipt month, equal operating outflows over a specified interval.

    Inputs are cash receipts/payments within the planning horizon, not
    economic revenue and COE automatically. Exclude debt interest,
    depreciation, unpaid labor and opportunity costs from operating payments;
    exclude taxes/withdrawals and investments entered separately. Allocate
    any leftover cents to earliest payment months. Other columns are zero.
    """
    rev, cost = _cent(receipts), _cent(operating_payments)
    receipt_month, first, last = map(_month,(receipt_month,first_cost_month,last_cost_month))
    if first > last:
        raise ValueError("First cost month must not exceed last cost month.")
    with localcontext() as ctx:
        ctx.prec = 40
        cents = int(cost*100)
        part, remainder = divmod(cents,last-first+1)
        return tuple(CashMonth(rev if i==receipt_month else D(0),
                               D(part+int(i-first<remainder))/100 if first<=i<=last else D(0))
                     for i in range(1,13))


@dataclass(frozen=True)
class CreditCashComponent:
    months: tuple[CashMonth, ...]
    included_disbursement: Decimal
    debt_service_in_horizon: Decimal
    payments_after_horizon: int
    debt_service_after_horizon: Decimal


def credit_cash_budget(report: SeasonalCredit, *, release_month: int,
                       include_disbursement: bool) -> CreditCashComponent:
    """Map a new modeled loan into a twelve-month cash horizon.

    Release occurs at the start of release_month; relative due month 1
    maps to its end. Explicitly include/exclude principal as cash inflow;
    exclude if already in opening cash or other recorded inflows. Not a
    schedule for an existing loan released before this horizon. Round each
    modeled payment to cents, HALF_UP; do not alter contractual balances.
    Report omitted later payments; never imply that the loan is paid off
    at the horizon. Only debt-service and funding columns are populated.
    """
    if not isinstance(report, SeasonalCredit) or not isinstance(include_disbursement,bool):
        raise ValueError("Expected a seasonal schedule and explicit disbursement choice.")
    start = _month(release_month)
    with localcontext() as ctx:
        ctx.prec = 40
        funding = _cent(report.principal,round_input=True) if include_disbursement else D(0)
        debt = [D(0)]*12
        later, count = D(0),0
        for row in report.payments:
            due = start+row.month-1
            if not isinstance(row.month,int) or row.month<1:
                raise ValueError("Invalid relative payment month.")
            payment = _cent(row.payment,round_input=True)
            if due<=12:
                debt[due-1] = _cent(debt[due-1]+payment)
            else:
                later += payment
                count += 1
        months = tuple(CashMonth(0,0,debt_service=v,
                                 financing_inflows=funding if i==start else D(0))
                       for i,v in enumerate(debt,1))
        return CreditCashComponent(months,funding,sum(debt,D(0)),count,later)


SCOPES = {"crop": ("receipts","operating_costs"),
          "credit": ("debt_service","financing_inflows")}


def replace_budget_columns(base, component, scope: str) -> tuple[CashMonth, ...]:
    """Replace, never add, a whole selected group of twelve monthly columns.

    Inputs must both be valid exact-cent CSV budgets. Reject nonzero
    component columns outside the scope to avoid silently dropping data.
    Reapplying a component produces the same result. Multiple activities
    or loans must be aggregated separately; each scope is a complete group.
    """
    if scope not in SCOPES:
        raise ValueError("Scope must be crop or credit.")
    a,b = _months(base),_months(component)
    budget_csv(a)
    budget_csv(b)
    chosen = SCOPES[scope]
    if any(getattr(row,k)!=0 for row in b for k in FIELDS if k not in chosen):
        raise ValueError("Component has nonzero values outside the selected columns.")
    return tuple(CashMonth(*(getattr(y,k) if k in chosen else getattr(x,k)
                             for k in FIELDS)) for x,y in zip(a,b))
