"""Check Python and browser reference cases for decision tools."""
from dataclasses import asdict
from decimal import Decimal
from pathlib import Path
import json
import math
import subprocess
from agrofinbr import yield_insurance,price_protection,feed_budget,FeedIngredient,compare_metric
root=Path(__file__).resolve().parents[1]
p=subprocess.run(["node",str(root/"tests/test_browser_decision.cjs")],check=True,text=True,capture_output=True,timeout=30)
raw=json.loads(next(x.removeprefix("Decision reference: ") for x in p.stdout.splitlines() if x.startswith("Decision reference: ")))
expected={"ins":yield_insurance(100,60,30,150,650000,80,140,200000,10000,20000,covered_event=True),
          "hedge":price_protection(4000,110,500000,5000,150,120,140,5,1000,500),
          "ration":feed_budget([FeedIngredient(20,30,8,.25,20),FeedIngredient(5,90,18,2)],3000,60000),
          "bench":compare_metric("yield_kg_per_ha","kg/ha",3600,3000)}
count=0
def check(a,b):
    global count
    if isinstance(b,dict):
        assert a.keys()==b.keys()
        for k,v in b.items(): check(a[k],v)
    elif isinstance(b,(list,tuple)):
        assert len(a)==len(b)
        for x,y in zip(a,b): check(x,y)
    elif isinstance(b,Decimal):
        assert math.isclose(a,float(b),rel_tol=1e-12,abs_tol=1e-8)
        count+=1
    else:
        assert a==b
        count+=1
for k,v in expected.items(): check(raw[k],asdict(v))
print(f"Python/JavaScript decision parity: {count} fields agree.")
