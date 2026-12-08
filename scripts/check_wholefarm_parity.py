"""Compare browser/Python whole-farm reference and annual financial ratios."""
from dataclasses import asdict
from decimal import Decimal
from pathlib import Path
import json
import math
import subprocess
from agrofinbr import Activity, CostLayers, InternalTransfer, consolidate_farm, BalanceSheet, financial_diagnosis

root = Path(__file__).resolve().parents[1]
run = subprocess.run(["node",str(root/"tests/test_browser_wholefarm.cjs")],cwd=root,
                     check=True,capture_output=True,text=True,timeout=30)
prefix = "Whole farm reference: "
browser = json.loads(next(x[len(prefix):] for x in run.stdout.splitlines() if x.startswith(prefix)))
r=consolidate_farm([Activity("graos",240000,CostLayers(120000,20000,10000),2),
                    Activity("leite",300000,CostLayers(180000,30000,20000),3)],
                   transfers=[InternalTransfer("graos","leite",40000)],
                   shared_costs=CostLayers(25000,15000,10000))
d=financial_diagnosis(BalanceSheet(200000,800000,100000,400000),
                      BalanceSheet(300000,900000,150000,350000),gross_revenue=550000,
                      net_farm_income=100000,interest_expense=30000,unpaid_labor_management=20000)
count=0
def check(actual, expected):
    global count
    if isinstance(actual, dict):
        for k,v in actual.items():
            check(v,expected[k])
    elif isinstance(actual,list):
        assert len(actual)==len(expected)
        for a,e in zip(actual,expected):
            check(a,e)
    elif isinstance(expected,Decimal):
        if isinstance(actual,str):
            assert Decimal(actual)==expected
        else:
            assert math.isclose(actual,float(expected),rel_tol=1e-12,abs_tol=1e-10)
        count+=1
    else:
        assert actual==expected
        count+=1
check(browser["r"],asdict(r))
check(browser["d"],asdict(d))
print(f"Python/JavaScript whole-farm parity: {count} fields agree.")
