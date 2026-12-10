"""Compose explicitly timed cash budgets; never infer cash from profit.

Components use the existing strict twelve-month CSV format. Replacement
of a column group is idempotent and rejects values in other columns.
"""
from collections.abc import Mapping
from dataclasses import dataclass
from decimal import Decimal, ROUND_HALF_UP, localcontext
from fractions import Fraction
import math
from .finance import _d
from .budget_io import FIELDS, MAX_CSV_AMOUNT, budget_csv
from .cashflow import CashMonth, LiquidityReport, _months, cash_liquidity
from .crop import CropSeasonComparison, CropSeasonResult
from .seasonal_credit import SeasonalCredit

D = Decimal
CENT = D(".01")
SHARE_STEP = D(".000001")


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


def _validate_schedule(schedule, *, require_full: bool) -> tuple[tuple[int, Decimal], ...]:
    if not isinstance(schedule, Mapping) or not 1 <= len(schedule) <= 12:
        raise ValueError("Schedule must map 1 to 12 calendar months (1..12) to percentage shares.")
    items = []
    with localcontext() as ctx:
        ctx.prec = 40
        for month, share in schedule.items():
            m = _month(month)
            if isinstance(share, bool):
                raise ValueError("Schedule shares must be positive percentages up to 100.")
            pct = _d(share)
            if not 0 < pct <= 100:
                raise ValueError("Schedule shares must be positive percentages up to 100.")
            # Match the browser's six-decimal percentage resolution.
            # Reject rather than round so an over-100% total cannot be hidden,
            # and keep rational allocation denominators bounded.
            normalized = pct.quantize(SHARE_STEP)
            if normalized != pct:
                raise ValueError("Schedule shares must be exact to six decimal places.")
            items.append((m, normalized))
        items.sort(key=lambda pair: pair[0])
        total = sum((pct for _, pct in items), D(0))
        if require_full and total != 100:
            raise ValueError("Schedule percentages must sum to exactly 100.")
        if not require_full and not 0 < total <= 100:
            raise ValueError("Horizon schedule percentages must be > 0 and <= 100.")
    return tuple(items)


def _allocate_cents(total_cents: int, items: tuple[tuple[int, Decimal], ...]) -> dict[int, Decimal]:
    """Allocate integer cents deterministically across months by exact rational shares."""
    if total_cents == 0:
        return {m: D("0.00") for m, _ in items}
    fracs = [Fraction(share) for _, share in items]
    lcm_den = math.lcm(*(f.denominator for f in fracs))
    weights = [int(f * lcm_den) for f in fracs]
    total_weight = sum(weights)
    parts = [divmod(total_cents * w, total_weight) for w in weights]
    allocated = [q for q, _ in parts]
    leftover = total_cents - sum(allocated)
    order = sorted(range(len(items)), key=lambda i: (-parts[i][1], items[i][0]))
    for i in order[:leftover]:
        allocated[i] += 1
    return {items[i][0]: D(allocated[i]) / 100 for i in range(len(items))}


def scheduled_crop_cash_budget(receipts, operating_payments, *,
                               receipt_schedule: Mapping[int, object],
                               operating_schedule: Mapping[int, object]) -> tuple[CashMonth, ...]:
    """Allocate 12-month cash receipts and operating payments using explicit monthly shares.

    Both schedules must map calendar months (1..12) to positive percentages
    summing to 100, exact to six decimal places. Leftover cents go to
    largest remainders (ties to earliest month). Other budget columns are zero.
    """
    rev, cost = _cent(receipts), _cent(operating_payments)
    r_items = _validate_schedule(receipt_schedule, require_full=True)
    c_items = _validate_schedule(operating_schedule, require_full=True)
    # Decimal multiplication and division use the active context. Protect
    # the conversion to integer cents and the allocation back to currency
    # from the caller's precision, including amounts near the CSV limit.
    with localcontext() as ctx:
        ctx.prec = 40
        r_map = _allocate_cents(int(rev * 100), r_items)
        c_map = _allocate_cents(int(cost * 100), c_items)
        rows = tuple(
            CashMonth(r_map.get(m, D("0.00")), c_map.get(m, D("0.00")))
            for m in range(1, 13)
        )
        budget_csv(rows)
        return rows


@dataclass(frozen=True)
class IntegratedCropCreditPlan:
    season: CropSeasonComparison
    credit_component: CreditCashComponent | None
    receipt_horizon_pct: Decimal
    operating_horizon_pct: Decimal
    base_cash_receipts: Decimal
    base_deferred_or_noncash_revenue: Decimal
    base_cash_operating_payments: Decimal
    base_excluded_coe: Decimal
    base_noncash_cot_ct_additions: Decimal
    stress_cash_receipts: Decimal
    stress_deferred_or_noncash_revenue: Decimal
    stress_cash_operating_payments: Decimal
    stress_excluded_coe: Decimal
    stress_noncash_cot_ct_additions: Decimal
    months_base: tuple[CashMonth, ...]
    months_stress: tuple[CashMonth, ...]
    base_liquidity: LiquidityReport
    stress_liquidity: LiquidityReport


def integrated_crop_credit_plan(
    season: CropSeasonComparison,
    *,
    receipt_schedule: Mapping[int, object],
    operating_payment_schedule: Mapping[int, object],
    credit: SeasonalCredit | None = None,
    release_month: int | None = None,
    include_disbursement: bool | None = None,
    opening_cash=0,
    minimum_reserve=0,
    other_months=None,
) -> IntegratedCropCreditPlan:
    """Connect an economic crop season and optional seasonal credit to 12-month liquidity.

    Never equates economic profit or COT/CT with cash. Only the user-declared
    in-horizon shares of economic revenue and COE enter monthly cash receipts
    and operating payments; deferred revenue, excluded COE and noncash
    COT/CT additions (depreciation, unpaid labor, own-capital/land opportunity)
    are tracked separately and excluded from cash. Contractual seasonal credit
    flows remain fixed between base and stress scenarios.
    """
    if not isinstance(season, CropSeasonComparison):
        raise ValueError("Expected a CropSeasonComparison.")
    r_items = _validate_schedule(receipt_schedule, require_full=False)
    c_items = _validate_schedule(operating_payment_schedule, require_full=False)
    if credit is None:
        if release_month is not None or include_disbursement is not None:
            raise ValueError("release_month and include_disbursement require a SeasonalCredit.")
        credit_comp = None
    else:
        if not isinstance(credit, SeasonalCredit):
            raise ValueError("Expected a SeasonalCredit.")
        if release_month is None or include_disbursement is None:
            raise ValueError("Provide both release_month and include_disbursement with credit.")
        credit_comp = credit_cash_budget(
            credit,
            release_month=release_month,
            include_disbursement=include_disbursement,
        )
    if other_months is None:
        base_template = tuple(CashMonth(D(0), D(0)) for _ in range(12))
    else:
        base_template = _months(other_months)
        budget_csv(base_template)
        if any(
            row.receipts or row.operating_costs or row.debt_service or row.financing_inflows
            for row in base_template
        ):
            raise ValueError("other_months may only populate taxes_withdrawals and capital_spending.")

    with localcontext() as ctx:
        ctx.prec = 40
        r_pct = sum((w for _, w in r_items), D(0))
        c_pct = sum((w for _, w in c_items), D(0))

        def _map_season(result: CropSeasonResult):
            coe_total = result.layers[0].total_cost
            ct_total = result.layers[-1].total_cost
            cash_rev = _cent(result.total_revenue * r_pct / 100, round_input=True)
            cash_op = _cent(coe_total * c_pct / 100, round_input=True)
            deferred_rev = result.total_revenue - cash_rev
            excluded_coe = coe_total - cash_op
            noncash_additions = ct_total - coe_total
            r_map = _allocate_cents(int(cash_rev * 100), r_items)
            c_map = _allocate_cents(int(cash_op * 100), c_items)
            crop_rows = tuple(
                CashMonth(r_map.get(m, D("0.00")), c_map.get(m, D("0.00")))
                for m in range(1, 13)
            )
            months = replace_budget_columns(base_template, crop_rows, "crop")
            if credit_comp is not None:
                months = replace_budget_columns(months, credit_comp.months, "credit")
            liq = cash_liquidity(months, opening_cash, minimum_reserve)
            return cash_rev, deferred_rev, cash_op, excluded_coe, noncash_additions, months, liq

        b_rev, b_def, b_op, b_exc, b_non, m_base, l_base = _map_season(season.base)
        s_rev, s_def, s_op, s_exc, s_non, m_stress, l_stress = _map_season(season.stress)
        return IntegratedCropCreditPlan(
            season=season,
            credit_component=credit_comp,
            receipt_horizon_pct=r_pct,
            operating_horizon_pct=c_pct,
            base_cash_receipts=b_rev,
            base_deferred_or_noncash_revenue=b_def,
            base_cash_operating_payments=b_op,
            base_excluded_coe=b_exc,
            base_noncash_cot_ct_additions=b_non,
            stress_cash_receipts=s_rev,
            stress_deferred_or_noncash_revenue=s_def,
            stress_cash_operating_payments=s_op,
            stress_excluded_coe=s_exc,
            stress_noncash_cot_ct_additions=s_non,
            months_base=m_base,
            months_stress=m_stress,
            base_liquidity=l_base,
            stress_liquidity=l_stress,
        )
