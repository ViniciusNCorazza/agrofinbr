"""Reference parity for machinery cost and metric capacity."""
from dataclasses import asdict
from decimal import Decimal
import json
import math
from pathlib import Path
import subprocess
from agrofinbr import compare_machinery, field_capacity

root=Path(__file__).resolve().parents[1]
run=subprocess.run(["node",str(root/"tests/test_browser_machinery.cjs")],cwd=root,
                   check=True,capture_output=True,text=True,timeout=30)
prefix="Machinery reference: "
result=json.loads(next(x[len(prefix):] for x in run.stdout.splitlines() if x.startswith(prefix)))
r=compare_machinery(300000,60000,10,8,500,annual_other_fixed_costs=10000,
                    fuel_litres_per_hour=15,fuel_price_per_litre=6,repairs_per_hour=25,
                    lubricants_per_hour=5,labor_per_hour=30,custom_cost_per_hour=250,
                    custom_fixed_cost=2000,maximum_own_hours=700)
expected={"r":asdict(r),"f":asdict(field_capacity(4,6,75,180))}
count=0
for section,fields in expected.items():
    assert fields.keys()==result[section].keys()
    for key,value in fields.items():
        actual=result[section][key]
        if isinstance(value,Decimal):
            assert math.isclose(float(value),actual,rel_tol=1e-12,abs_tol=1e-8),key
        else:
            assert actual==value,key
        count+=1
print(f"Python/JavaScript machinery parity: {count} fields agree.")
