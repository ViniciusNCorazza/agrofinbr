"""Numerically compare the public Python and browser risk implementations."""
from dataclasses import asdict, replace
import json
import math
from pathlib import Path
import subprocess
import sys

from agrofinbr import Triangular, RiskAssumptions, compare_risks


def main():
    root = Path(__file__).resolve().parents[1]
    a = RiskAssumptions(Triangular(800, 1000, 1200), Triangular(90, 120, 150),
                        Triangular(65, 75, 95), Triangular(18000, 20000, 24000), -.3)
    b = replace(a, quantity=Triangular(850, 1100, 1300),
                fixed_cost=Triangular(23000, 25000, 28000))
    r = compare_risks(a, b, samples=10000, seed=42)
    try:
        node = subprocess.run(["node", str(root / "tests/test_browser_risk.cjs")],
                              cwd=root, capture_output=True, text=True, timeout=60, check=True)
        prefix = "Reference default summaries: "
        line = next(x for x in node.stdout.splitlines() if x.startswith(prefix))
        browser = json.loads(line[len(prefix):])
    except (OSError, subprocess.SubprocessError, ValueError, StopIteration):
        print("Unable to obtain browser risk reference results.", file=sys.stderr)
        return 1
    if (browser["samples"], browser["seed"], browser["generator"]) != (
            r.project_a.samples, r.project_a.seed, r.project_a.generator):
        print("Risk execution metadata mismatch.", file=sys.stderr)
        return 1
    total = 0
    for section, summary in (("a", r.project_a.summary), ("b", r.project_b.summary),
                             ("difference", r.difference_b_minus_a)):
        for field, value in asdict(summary).items():
            actual = browser[section][field]
            if not math.isclose(value, actual, rel_tol=1e-10, abs_tol=1e-8):
                print(f"Numerical parity mismatch: {section}.{field}", file=sys.stderr)
                return 1
            total += 1
    print(f"Python/JavaScript Monte Carlo parity: {total} numerical indicators and execution metadata agree.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
