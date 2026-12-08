"""Compare the Python and JavaScript cost reference cases."""
from dataclasses import asdict
import json
import math
from pathlib import Path
import subprocess
from agrofinbr import economic_budget

root = Path(__file__).resolve().parents[1]
run = subprocess.run(["node", str(root / "tests/test_browser_economics.cjs")],
                     cwd=root, capture_output=True, text=True, timeout=30, check=True)
prefix = "Economic reference: "
result = json.loads(next(line[len(prefix):] for line in run.stdout.splitlines()
                         if line.startswith(prefix)))
expected = asdict(economic_budget(100000, 70000, depreciation=18000,
                                  management_remuneration=12000,
                                  own_fixed_capital_opportunity=18000,
                                  land_opportunity=10000, quantity=10000))
assert set(result) == set(expected)
for key, value in expected.items():
    assert math.isclose(float(value), result[key], rel_tol=1e-12, abs_tol=1e-8), key
print(f"Python/JavaScript economic budget parity: {len(expected)} fields agree.")
