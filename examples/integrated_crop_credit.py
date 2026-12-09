"""Example: connecting a fictional crop season and seasonal credit to 12-month liquidity."""
from agrofinbr import crop_season, integrated_crop_credit_plan, seasonal_credit

season = crop_season(
    area_ha=100,
    sold_yield_per_ha=60,
    unit_price=120,
    coe_per_ha=4000,
    cot_additions_per_ha=500,
    ct_additions_per_ha=300,
    yield_change_pct=-20,
    price_change_pct=-10,
    coe_change_pct=10,
)
loan = seasonal_credit(
    principal=200000,
    annual_effective_rate_pct=12,
    first_principal_month=12,
    interval_months=12,
    principal_installments=2,
)
plan = integrated_crop_credit_plan(
    season,
    receipt_schedule={4: 40, 6: 30},
    operating_payment_schedule={1: 50, 2: 30},
    credit=loan,
    release_month=1,
    include_disbursement=True,
    opening_cash=50000,
    minimum_reserve=20000,
)
print(
    f"Base economic profit (CT): R$ {season.base.layers[-1].margin_total:,.2f} | "
    f"In-horizon cash receipts ({plan.receipt_horizon_pct}%): R$ {plan.base_cash_receipts:,.2f}"
)
print(
    f"Base min cash (month {plan.base_liquidity.minimum_cash_month}): "
    f"R$ {plan.base_liquidity.minimum_cash:,.2f} | "
    f"Stress min cash (month {plan.stress_liquidity.minimum_cash_month}): "
    f"R$ {plan.stress_liquidity.minimum_cash:,.2f}"
)
if plan.credit_component is not None:
    print(
        f"Post-horizon debt payments: {plan.credit_component.payments_after_horizon} "
        f"(R$ {plan.credit_component.debt_service_after_horizon:,.2f})"
    )
