"""Compare browser study output to Python, preserving exact money units."""
import json
import math
import subprocess
from dataclasses import asdict
from decimal import Decimal
from pathlib import Path
from agrofinbr import analyze_study, parse_study_json

root = Path(__file__).resolve().parents[1]
run = subprocess.run(["node", str(root / "tests/test_browser_study.cjs")],
                     text=True, capture_output=True, check=True, timeout=30)
cases = json.loads(next(s.removeprefix("Study parity: ") for s in run.stdout.splitlines()
                        if s.startswith("Study parity: ")))
count = 0
cents = {"known_future_debt_service", "settlement_reserve_shortfall",
         "delta_settlement_shortfall_vs_baseline"}
numeric_decimals = {"receipts_shock_pct", "operating_costs_shock_pct",
                    "base_coverage_ratio", "stress_coverage_ratio"}
for data, browser in cases:
    report = analyze_study(parse_study_json(json.dumps(data)))
    assert browser["baseline"] == report.baseline
    for section in ("periods", "modules"):
        expected = getattr(report, section)
        assert len(expected) == len(browser[section])
        for row, actual in zip(expected, browser[section]):
            fields = asdict(row)
            assert actual.keys() == fields.keys()
            for key, value in fields.items():
                got = actual[key]
                if isinstance(value, Decimal) and key in numeric_decimals:
                    assert math.isclose(got, float(value), rel_tol=1e-12, abs_tol=1e-10), (key, got, value)
                elif isinstance(value, Decimal):
                    assert Decimal(got) == value * (100 if key in cents else 1000000), (key, got, value)
                elif isinstance(value, float):
                    assert math.isclose(got, value, rel_tol=1e-10, abs_tol=1e-7), (key, got, value)
                elif isinstance(value, tuple):
                    assert got == list(value)
                else:
                    assert got == value, (key, got, value)
                count += 1
print(f"Python/browser study parity: {count} fields agree across {len(cases)} cases.")
