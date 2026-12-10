"""Compare the Python crop season report with the browser's rational reference."""
from dataclasses import asdict
from decimal import Decimal
from pathlib import Path
import json
import math
import subprocess
from agrofinbr import crop_season, scheduled_crop_cash_budget

root=Path(__file__).resolve().parents[1]
run=subprocess.run(["node",str(root/"tests/test_browser_crop.cjs")],cwd=root,
                   check=True,capture_output=True,text=True,timeout=30)
prefix="Crop reference: "
actual=json.loads(next(s[len(prefix):] for s in run.stdout.splitlines() if s.startswith(prefix)))
expected=asdict(crop_season(100,60,150,5000,cot_additions_per_ha=500,ct_additions_per_ha=1000))
count=0
def check(a,b):
    global count
    if isinstance(b,dict):
        assert a.keys()==b.keys()
        for k,v in b.items():
            check(a[k],v)
    elif isinstance(b,(tuple,list)):
        assert len(a)==len(b)
        for x,y in zip(a,b):
            check(x,y)
    elif isinstance(b,Decimal):
        assert math.isclose(a,float(b),rel_tol=1e-12,abs_tol=1e-8)
        count+=1
    else:
        assert a==b
        count+=1
check(actual,expected)
sched_prefix="Scheduled cash reference: "
sched_actual=json.loads(next(s[len(sched_prefix):] for s in run.stdout.splitlines() if s.startswith(sched_prefix)))
sched_expected=scheduled_crop_cash_budget("100.01","1000.01",receipt_schedule={6:"33.33",8:"33.33",10:"33.34"},operating_schedule={1:"35",2:"25",4:"20",5:"20"})
assert len(sched_actual)==12==len(sched_expected)
for js_pair,py_row in zip(sched_actual,sched_expected):
    assert [int(js_pair[0]),int(js_pair[1])]==[int(py_row.receipts*100),int(py_row.operating_costs*100)]
    count+=2
edge_prefix="Scheduled cash boundary reference: "
edge_actual=json.loads(next(s[len(edge_prefix):] for s in run.stdout.splitlines() if s.startswith(edge_prefix)))
edge_expected=scheduled_crop_cash_budget("999999999999.99","123456789.12",
    receipt_schedule={1:"0.000001",12:"99.999999"},
    operating_schedule={2:"33.333333",3:"33.333333",4:"33.333334"})
assert len(edge_actual)==12==len(edge_expected)
for js_pair,py_row in zip(edge_actual,edge_expected):
    assert [int(js_pair[0]),int(js_pair[1])]==[int(py_row.receipts*100),int(py_row.operating_costs*100)]
    count+=2
print(f"Python/JavaScript crop budget parity: {count} fields agree.")
