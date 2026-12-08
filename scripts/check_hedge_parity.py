"""Compare independent browser integer arithmetic to Decimal API."""
import json
import math
import subprocess
from dataclasses import asdict
from decimal import Decimal
from pathlib import Path
from agrofinbr import hedge_scenario
root=Path(__file__).resolve().parents[1]
run=subprocess.run(["node",str(root/"tests/test_browser_hedge.cjs")],check=True,text=True,capture_output=True,timeout=30)
cases=json.loads(next(s.removeprefix("Hedge parity: ") for s in run.stdout.splitlines() if s.startswith("Hedge parity: ")))
count=0
for inputs,actual in cases:
    expected=asdict(hedge_scenario(**inputs))
    assert actual.keys()==expected.keys()
    for k,v in expected.items():
        if isinstance(v,Decimal):
            assert math.isclose(actual[k],float(v),rel_tol=1e-12,abs_tol=1e-8),(k,actual[k],v)
        else:
            assert actual[k]==v,(k,actual[k],v)
        count+=1
print(f"Hedge parity: {count} fields across {len(cases)} scenarios.")
