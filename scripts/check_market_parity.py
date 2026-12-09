"""Compare market sample statistics across Python and browser models."""
import json
import math
import os
import subprocess
from decimal import Decimal
from dataclasses import asdict
from pathlib import Path
from agrofinbr import summarize_market, historical_price_profiles
root=Path(__file__).resolve().parents[1]
p=subprocess.run(["node",str(root/"tests/test_browser_market.cjs")],check=True,capture_output=True,text=True,timeout=90,env={**os.environ,"AGROFINBR_PROFILE_PARITY":"1"})
cases=[json.loads(next(s.removeprefix(prefix) for s in p.stdout.splitlines() if s.startswith(prefix))) for prefix in ("Market parity: ", "Supplemental parity: ", "CEPEA parity: ")]
actual=[];expected=[];raw_cases=[]
for raw, summaries in cases:
    raw_cases.append(raw)
    actual.extend(summaries)
    expected.extend(summarize_market(raw,as_of="2026-12-08"))
for filename,summaries in json.loads(next(s.removeprefix("Archive parity: ") for s in p.stdout.splitlines() if s.startswith("Archive parity: "))):
    raw=json.loads((root/"docs"/filename).read_text(encoding="utf-8"))
    raw_cases.append(raw)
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

# Compare the new descriptive indicators independently of the rendering layer.
profile_rows=json.loads(next(s.removeprefix("Profile parity: ") for s in p.stdout.splitlines() if s.startswith("Profile parity: ")))
identity=("product","market","unit","kind","frequency","source")
def key(days, record):
    return (days,*(record[k] for k in identity))
profiles={}
for days, row in profile_rows:
    k=key(days,row)
    assert k not in profiles, k
    profiles[k]=row
assert len(profiles)==2085
fields=0
for raw in raw_cases:
    for days in (0,30,90,365,1825):
        for expected_profile in historical_price_profiles(raw,as_of="2026-12-08",days=days):
            record=asdict(expected_profile)
            actual_profile=profiles.pop(key(days,record))
            assert actual_profile.keys()==record.keys()
            for name, value in record.items():
                if isinstance(value,Decimal):
                    assert actual_profile[name] is not None and math.isclose(actual_profile[name],float(value),rel_tol=1e-10,abs_tol=1e-8),(name,actual_profile[name],value,key(days,record))
                else:
                    assert actual_profile[name]==value,(name,actual_profile[name],value,key(days,record))
                fields+=1
assert not profiles
print(f"Price profile parity: {fields} fields across {len(profile_rows)} series/window combinations.")

# Verify the exact-interval correlation against the independent Decimal model.
from agrofinbr import market_return_correlation
raw_by_key={tuple(row[:6]):row for case in raw_cases for row in case[1]}
corr_rows=json.loads(next(s.removeprefix("Correlation parity: ") for s in p.stdout.splitlines() if s.startswith("Correlation parity: ")))
corr_count=0
for days,ka,kb,actual_corr in corr_rows:
    left,right=raw_by_key[tuple(json.loads(ka))],raw_by_key[tuple(json.loads(kb))]
    expected_corr=asdict(market_return_correlation(["agrofinbr-market-v1",[left,right]],0,1,as_of="2026-12-08",days=days))
    assert actual_corr.keys()==expected_corr.keys()
    for name,value in expected_corr.items():
        if isinstance(value,Decimal):
            assert actual_corr[name] is not None and math.isclose(actual_corr[name],float(value),rel_tol=1e-9,abs_tol=1e-8),(name,actual_corr[name],value,ka,kb,days)
        else:
            assert actual_corr[name]==value,(name,actual_corr[name],value,ka,kb,days)
        corr_count+=1
print(f"Return correlation parity: {corr_count} fields across {len(corr_rows)} compatible pair/window combinations.")
