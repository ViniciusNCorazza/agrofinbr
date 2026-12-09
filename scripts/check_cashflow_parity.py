"""Cross-check browser cash calculations and CSV against Python Decimal.

Deterministic synthetic inputs only. Money comparisons are exact to cents
with ROUND_HALF_UP; classifications are compared before rounding.
"""
import csv
import io
import json
import math
import random
import subprocess
from decimal import Decimal as D, ROUND_HALF_UP
from pathlib import Path

from agrofinbr import CashMonth, liquidity_stress

ROOT = Path(__file__).resolve().parents[1]
KEYS = ("receipts", "operating", "taxes", "capital", "debt", "funding")
FIELDS = ("receipts", "operating_costs", "taxes_withdrawals", "capital_spending",
          "debt_service", "financing_inflows")
ROW_FIELDS = ("opening_cash", *FIELDS, "cash_before_debt", "net_cash_flow",
              "closing_cash", "reserve_shortfall")
SUMMARY = dict(zip(KEYS, FIELDS)) | {
    "opening": "opening_cash", "reserve": "minimum_reserve",
    "available": "cash_before_debt", "afterDebt": "cash_after_debt",
    "closing": "closing_cash", "min": "minimum_cash",
    "shortfall": "maximum_reserve_shortfall", "required": "required_opening_cash",
}


def cents(x):
    return x.quantize(D(".01"), rounding=ROUND_HALF_UP)


def make_case(months, opening=0, reserve=0, rs=0, cs=0):
    return dict(months=months, opening=opening, reserve=reserve,
                receiptShock=rs, costShock=cs)


def main():
    rng = random.Random(20261209)
    zero = dict.fromkeys(KEYS, 0)
    cases = [make_case([dict(zero, receipts=.3, operating=.1, debt=.2)]+[zero]*11),
             make_case([dict(zero, receipts=.01, operating=.01)]+[zero]*11, rs=-50),
             make_case([dict(zero, receipts=999999999999.99)]*12)]
    for i in range(300):
        max_cents = 10**14-1 if i % 10 == 0 else 10**9
        months = [{k: rng.randrange(max_cents)/100 if rng.randrange(4) else 0 for k in KEYS}
                  for _ in range(12)]
        cases.append(make_case(months, rng.randrange(max_cents)/100, rng.randrange(max_cents)/100,
                               rng.randrange(-10000, 100001)/100,
                               rng.randrange(-10000, 100001)/100))
    run = subprocess.run(["node", str(ROOT/"tests/test_browser_cashflow.cjs"), "--parity"],
                         input=json.dumps(cases), text=True, capture_output=True,
                         cwd=ROOT, check=True, timeout=45)
    prefix="Cashflow parity: "
    reports = json.loads(next(line[len(prefix):] for line in run.stdout.splitlines()
                              if line.startswith(prefix)))
    assert len(cases) == len(reports)
    checked = 0
    for i, (case, actual) in enumerate(zip(cases, reports)):
        months = [CashMonth(*(D(str(m[k])) for k in KEYS)) for m in case["months"]]
        expected = liquidity_stress(months, D(str(case["opening"])), D(str(case["reserve"])),
                                    receipts_change_pct=D(str(case["receiptShock"])),
                                    operating_costs_change_pct=D(str(case["costShock"])))
        rows = list(csv.reader(io.StringIO(actual["csv"].lstrip("\ufeff")), delimiter=";"))
        assert len(rows)==25
        for scenario, (mode, py) in enumerate(expected.items()):
            js = actual["reports"][scenario]
            assert js["minMonth"] == py.minimum_cash_month, (i, mode, "minimum month")
            assert js["monthsBelow"] == list(py.months_below_reserve), (i, mode, "reserve months")
            if py.coverage_ratio is None:
                assert js["coverage"] is None
            else:
                assert math.isclose(js["coverage"], float(py.coverage_ratio), rel_tol=1e-12, abs_tol=1e-12)
            for k, field in SUMMARY.items():
                assert D(js["values"][k]) == cents(getattr(py, field)), (i,mode,k)
                checked += 1
            assert D(js["values"]["gap"]) == cents(max(D(0),-py.minimum_cash))
            checked += 1
            for j, py_row in enumerate(py.rows):
                row = rows[1+scenario*12+j]
                assert row[:2] == ["Estresse" if scenario else "Base", str(j+1)]
                assert len(row)==2+len(ROW_FIELDS)
                for value, field in zip(row[2:], ROW_FIELDS):
                    want=cents(getattr(py_row, field))
                    assert D(value.replace(",", ".")) == want, (i,mode,j,field,value,want)
                    checked += 1
    print(f"Cashflow parity: {len(cases)} budgets, {checked} exact-cent values, identical deficit/reserve classifications.")


if __name__ == "__main__":
    main()
