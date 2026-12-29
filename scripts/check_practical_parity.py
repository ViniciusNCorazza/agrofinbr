"""Cross-language checks for practical livestock and seasonal finance."""
from dataclasses import asdict
from decimal import Decimal
from fractions import Fraction
import json
import math
from pathlib import Path
import subprocess
from agrofinbr import (CashMonth, credit_cash_budget, crop_season, integrated_crop_credit_plan,
                       parse_debt_schedule, seasonal_schedule_csv)
from agrofinbr import feedlot_budget, finishing_gain, dairy_cost_detail, seasonal_credit

root = Path(__file__).resolve().parents[1]
def extract(file,prefix):
    p=subprocess.run(["node",str(root/"tests"/file)],cwd=root,capture_output=True,text=True,check=True,timeout=30)
    return json.loads(next(s[len(prefix):] for s in p.stdout.splitlines() if s.startswith(prefix)))
def near(a,b):
    if isinstance(b,Decimal):
        assert math.isclose(a,float(b),rel_tol=1e-10,abs_tol=1e-8),(a,b)
    else:
        assert a==b,(a,b)
liv=extract("test_browser_livestock.cjs","Practical livestock reference: ")
report=feedlot_budget(heads_placed=100,heads_sold=99,days=100,initial_weight_kg=360,
                      daily_gain_kg=1.5,carcass_yield_pct=55,purchase_price_per_head=3000,
                      feed_cost_per_head_day=12,other_cost_per_head_day=2,other_lot_cost=10000,
                      sale_price_per_arroba=280,animal_days=9950)
gain=finishing_gain(report,50)
for a,b in (("nonpurchase","nonpurchase_cost"),("liveGain","live_gain_kg_sold_heads"),
            ("costLiveGain","cost_per_live_gain_kg"),("carcassGain","estimated_carcass_gain_arrobas"),
            ("costCarcassGain","cost_per_estimated_gain_arroba")):
    near(liv["gain"][a],getattr(gain,b))
d=dairy_cost_detail(days=30,average_lactating_cows=50,liters_produced=30000,liters_sold=29000,
                   milk_price_per_liter=2.5,feed=30000,paid_labor=6000,animal_health=2000,
                   reproduction=1000,energy_fuel=2000,other_operating=4000,depreciation=7000,
                   unpaid_management=5000,own_resources_opportunity=4000,other_revenue=2000)
expected={"perCow":d.liters_per_cow_day,"revenue":d.economics.revenue,"milkRevenue":d.milk_revenue,
          "coe":d.economics.coe,"cot":d.economics.cot,"ct":d.economics.ct,
          "grossMargin":d.economics.gross_margin,"netMargin":d.economics.net_margin,
          "economicProfit":d.economics.economic_profit,"costProduced":d.total_cost_per_produced_liter,
          "costSold":d.total_cost_per_sold_liter,"feedProduced":d.feed_cost_per_produced_liter,
          "coeBreakEven":d.coe_break_even_price,"cotBreakEven":d.cot_break_even_price,"ctBreakEven":d.ct_break_even_price}
for k,v in expected.items(): near(liv["detail"][k],v)
raw=extract("test_browser_investment.cjs","Seasonal credit reference: ")
count=5+len(expected)
for k,mode in (("seasonal","at_first_payment"),("monthly","monthly")):
    expected=asdict(seasonal_credit(120000,10,12,12,3,grace_interest=mode))
    rows=expected.pop("payments")
    for field,value in expected.items(): near(raw[k][field],value);count+=1
    assert len(raw[k]["payments"])==len(rows)
    for a,b in zip(raw[k]["payments"],rows):
        for field,value in b.items(): near(a[field],value);count+=1
print(f"Python/JavaScript practical parity: {count} fields agree.")

def verify_seasonal_cash():
    """Compare both engines to exact half-cent bounds, without approximating roots."""
    cases = []
    for first, step, n in ((1, 1, 12), (5, 3, 5), (6, 6, 2), (12, 12, 12), (60, 12, 46)):
        for principal in (100.04, 100.25, 24000, 99999999.99):
            for rate in (0, 1, 10, 10.25, 12.5, 100):
                for mode in ("at_first_payment", "monthly"):
                    cases.append([principal, rate, first, step, n, mode, None])

    # A July investment plus two operating outlays and two harvest receipts.
    # The initial equity contribution covers only the purchase less the loan.
    plans = []
    for mode in ("at_first_payment", "monthly"):
        plan = integrated_crop_credit_plan(
            crop_season(1, 40, 1000, 5000), receipt_schedule={6: 25, 12: 75},
            operating_payment_schedule={1: 60, 2: 40}, opening_cash=6000,
            credit=seasonal_credit(24000, 10.25, 6, 6, 2, grace_interest=mode),
            release_month=1, include_disbursement=True,
            other_months=[CashMonth(0, 0, capital_spending=30000)] + [CashMonth(0, 0)] * 11,
        )
        for scenario in (plan.base_liquidity, plan.stress_liquidity):
            flows = [-30000] + [float(x.receipts - x.operating_costs) for x in scenario.rows]
            cases.append([24000, 10.25, 6, 6, 2, mode, flows])
            plans.append(scenario)
    output = subprocess.check_output(
        ["node", str(root / "tests/test_browser_investment.cjs"), "--seasonal-cases"],
        input=json.dumps(cases), text=True, timeout=30,
    )
    half = Fraction(1, 200)
    payments = 0
    for args, result in zip(cases, json.loads(output, parse_float=Decimal), strict=True):
        p, rate, first, step, n, mode, flows = args
        dated, debts, later, balances, gap = result
        loan = seasonal_credit(p, rate, first, step, n, grace_interest=mode)
        assert dated == seasonal_schedule_csv(loan, "2026-07", include_disbursement=True)
        cash = credit_cash_budget(loan, release_month=1, include_disbursement=True)
        assert debts == [x.debt_service * 100 for x in cash.months]
        assert later == cash.debt_service_after_horizon * 100
        if flows:
            plan = plans.pop(0)
            assert balances == [0] + [x.closing_cash for x in plan.rows]
            assert gap == plan.maximum_reserve_shortfall
        principal = Fraction(str(p))
        growth = 1 + Fraction(str(rate)) / 100
        previous = 0
        rows = parse_debt_schedule(dated)
        assert len(rows) == first + step * (n - 1)
        for month, (idx, payment, funding) in enumerate(rows, 1):
            assert idx == 2026 * 12 + 5 + month
            assert funding == (principal if month == 1 else 0)
            grace = month < first
            if (grace and mode != "monthly") or (not grace and (month-first) % step):
                assert payment == 0
                continue
            remaining = n if grace else n - (month-first) // step
            opening = principal * remaining / n
            closing = opening if grace else opening - principal / n
            # Rounded payment plus closing principal brackets the amount
            # due. Raising positive quantities to the 12th power removes
            # fractional exponents and preserves the inclusive lower tie.
            observed = Fraction(payment) + closing
            target = opening**12 * growth**(month - previous)
            assert (observed-half)**12 <= target < (observed+half)**12, (args, month, payment)
            previous = month
            payments += 1
    print(f"Seasonal cash: {len(cases)} schedules, {payments} payment bounds and 4 crop budgets.")


verify_seasonal_cash()
