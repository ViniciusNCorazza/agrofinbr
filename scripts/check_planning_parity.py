"""Compare independent exact geometric and simplex optimizers, and land costs."""
from fractions import Fraction
from decimal import Decimal
from pathlib import Path
import json
import subprocess
from agrofinbr import PlanActivity,ResourceLimit,optimize_farm_plan,LandPayment,compare_land_payments

root=Path(__file__).resolve().parents[1]
run=subprocess.run(["node",str(root/"tests/test_browser_planning.cjs")],cwd=root,check=True,
                   capture_output=True,text=True,timeout=30)
def extract(prefix):
    return json.loads(next(s[len(prefix):] for s in run.stdout.splitlines() if s.startswith(prefix)))

cases=extract("Planning cases: ")
for case in cases:
    p=case["p"]
    result=optimize_farm_plan([PlanActivity(**x) for x in p["activities"]],
                              [ResourceLimit(**x) for x in p["resources"]])
    assert result.status==case["status"]
    if result.status=="optimal":
        assert result.objective_value==Fraction(case["objective"])
        assert result.certified_upper_bound==result.objective_value
    else:
        assert [(s.code,s.shortfall) for s in result.shortfalls]==[
            (s["code"],Fraction(s["shortfall"])) for s in case["shortfalls"]]
print(f"Python/JavaScript exact optimization parity: {len(cases)} problems agree.")
reference=extract("Land reference: ")
offers=[LandPayment("cash","cash",1800),LandPayment("units","product_units",12),LandPayment("share","revenue_share",20)]
count=0
def equal(x,y):
    global count
    if y is None or isinstance(y,bool):
        assert x==y
    else:
        a=Fraction(x);b=Fraction(y)
        # Python Decimal division may be rounded at 40 significant digits.
        assert abs(a-b)<=max(Fraction(1,10**30),abs(b)*Fraction(1,10**30))
    count+=1
for name,yield_,price in (("base",60,150),("stress",45,120)):
    p=compare_land_payments(100,yield_,price,6000,target_per_ha=500,offers=offers)
    q=reference[name]
    for k,v in (("revenue",p.revenue_per_ha),("available",p.available_for_land_per_ha),("maximum",p.max_payment_per_ha)):
        equal(q[k],v)
    for a,b in zip(q["rows"],p.offers):
        for k,v in (("payment",b.payment_per_ha),("result",b.tenant_result_per_ha),
                    ("total",b.total_tenant_result),("meets",b.meets_target),("be",b.break_even_yield)):
            equal(a[k],v)
print(f"Python/JavaScript land payment parity: {count} fields agree.")
