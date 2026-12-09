"""Compare market sample statistics across Python and browser models."""
import json
import math
import subprocess
from decimal import Decimal
from dataclasses import asdict
from pathlib import Path
from agrofinbr import summarize_market
root=Path(__file__).resolve().parents[1]
p=subprocess.run(["node",str(root/"tests/test_browser_market.cjs")],check=True,capture_output=True,text=True,timeout=30)
cases=[json.loads(next(s.removeprefix(prefix) for s in p.stdout.splitlines() if s.startswith(prefix))) for prefix in ("Market parity: ", "Supplemental parity: ", "CEPEA parity: ")]
actual=[];expected=[]
for raw, summaries in cases:
    actual.extend(summaries)
    expected.extend(summarize_market(raw,as_of="2026-12-08"))
for filename,summaries in json.loads(next(s.removeprefix("Archive parity: ") for s in p.stdout.splitlines() if s.startswith("Archive parity: "))):
    raw=json.loads((root/"docs"/filename).read_text(encoding="utf-8"))
    actual.extend(summaries)
    expected.extend(summarize_market(raw,as_of="2026-12-08"))
assert len(expected)==len(actual)==417
count=0
for a,b in zip(actual,expected):
    b=asdict(b)
    assert a.keys()==b.keys()
    for k,v in b.items():
        if isinstance(v,Decimal):
            assert math.isclose(a[k],float(v),rel_tol=1e-12,abs_tol=1e-8),(k,a[k],v)
        else:
            assert a[k]==v,(k,a[k],v)
        count+=1
print(f"Market parity: {count} fields across {len(actual)} separate series.")
