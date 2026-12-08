"""Cross-language checks for practical livestock and seasonal finance."""
from dataclasses import asdict
from decimal import Decimal
import json
import math
from pathlib import Path
import subprocess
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
