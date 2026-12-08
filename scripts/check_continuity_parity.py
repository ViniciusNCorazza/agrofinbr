"""Compare exact-cent and seeded portfolio outputs against browser models."""
import json
import math
import subprocess
from dataclasses import asdict
from decimal import Decimal
from pathlib import Path
from agrofinbr import (SuccessionShare, succession_scenario, PortfolioActivity,
                       RiskAssumptions, Triangular, simulate_portfolio_risk)

root = Path(__file__).resolve().parents[1]
run = subprocess.run(["node", str(root / "tests/test_browser_continuity.cjs")],
                     text=True, capture_output=True, check=True, timeout=30)
actual = json.loads(next(s.removeprefix("Continuity reference: ") for s in run.stdout.splitlines()
                         if s.startswith("Continuity reference: ")))
s = succession_scenario(100000, 900000, 200000, debt_due_now=100000,
                        transfer_costs=50000, minimum_reserve=20000,
                        shares=[SuccessionShare("P1", 5000, 10000), SuccessionShare("P2", 5000, 0)])
tiny = succession_scenario("0.05", 0, 0, debt_due_now=0, transfer_costs=0,
                           shares=[SuccessionShare("P1", 3333, 5000), SuccessionShare("P2", 3333, 5000),
                                   SuccessionShare("P3", 3334, 5000)])
def fixed(x):
    return Triangular(x, x, x)
a = RiskAssumptions(Triangular(800,1000,1200), Triangular(90,120,150), fixed(75), fixed(20000), -.3)
b = RiskAssumptions(Triangular(350,400,450), Triangular(240,270,300), fixed(185), fixed(18000))
p = simulate_portfolio_risk([PortfolioActivity("A1",a,.6), PortfolioActivity("A2",b,.3)],
                            shared_cost=Triangular(4000,5000,6000), samples=10000, seed=42)

def check(a, b):
    if isinstance(b, dict):
        assert a.keys() == b.keys(), (a.keys(), b.keys())
        return sum(check(a[k], v) for k, v in b.items())
    if isinstance(b, (tuple, list)):
        assert len(a) == len(b)
        return sum(check(x, y) for x,y in zip(a,b))
    if isinstance(b, Decimal):
        assert int(a) == b * 100, (a,b)
    elif isinstance(b, float):
        assert math.isclose(a,b,rel_tol=1e-10,abs_tol=1e-7), (a,b)
    else:
        assert a == b, (a,b)
    return 1

from agrofinbr import parse_modules_json
modules = parse_modules_json(json.dumps(actual.pop('modules')))
assert modules[1] == '2026-01'
assert modules[2][0] == '10000'
assert modules[3][1][0] == ['P1','5000','10000']
count = check(actual, {"s":asdict(s),"p":asdict(p),"tiny":asdict(tiny)})
print(f"Python/JavaScript continuity parity: {count} fields agree.")
