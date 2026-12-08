"""Compare the Python crop season report with the browser's rational reference."""
from dataclasses import asdict
from decimal import Decimal
from pathlib import Path
import json
import math
import subprocess
from agrofinbr import crop_season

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
print(f"Python/JavaScript crop budget parity: {count} fields agree.")
