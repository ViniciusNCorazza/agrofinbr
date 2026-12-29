"""Cross-language parity checks for core budget, livestock, and investment pages."""
from decimal import Decimal
from fractions import Fraction
from itertools import accumulate
import json
import math
from pathlib import Path
from random import Random
import subprocess

from agrofinbr import (
    dairy_budget,
    evaluate_investment,
    feedlot_budget,
    financing_schedule,
    financing_dated_schedule_csv,
    stress_test,
)

ROOT = Path(__file__).resolve().parents[1]


def extract(test_file: str, prefix: str):
    proc = subprocess.run(
        ["node", str(ROOT / "tests" / test_file)],
        cwd=ROOT,
        capture_output=True,
        text=True,
        check=True,
        timeout=30,
    )
    return json.loads(
        next(s[len(prefix):] for s in proc.stdout.splitlines() if s.startswith(prefix))
    )


def near(a, b) -> None:
    if b is None:
        assert a is None, (a, b)
    elif isinstance(b, Decimal):
        assert math.isclose(a, float(b), rel_tol=1e-10, abs_tol=1e-8), (a, b)
    else:
        assert a == b, (a, b)


def verify_budget(rows) -> int:
    expected_rows = stress_test(1000, 120, 75, 20000)
    assert len(rows) == 6
    count = 0
    for idx, py in enumerate(expected_rows):
        js = rows[idx]
        assert js["name"] == py.scenario.name
        count += 1
        for js_key, py_val in (
            ("quantity", py.quantity),
            ("price", py.price),
            ("variable", py.variable_cost_per_unit),
            ("fixed", py.fixed_cost),
            ("revenue", py.budget.revenue),
            ("cost", py.budget.total_cost),
            ("result", py.budget.operating_result),
            ("margin", py.budget.margin_pct),
            ("breakEven", py.budget.break_even_price),
            ("difference", py.change_from_base),
        ):
            near(js[js_key], py_val)
            count += 1
    custom = rows[5]
    py_custom = expected_rows[3]  # [-20, -15, 15, 5] matches Choque combinado
    assert custom["name"] == "Personalizado"
    count += 1
    for js_key, py_val in (
        ("quantity", py_custom.quantity),
        ("price", py_custom.price),
        ("variable", py_custom.variable_cost_per_unit),
        ("fixed", py_custom.fixed_cost),
        ("revenue", py_custom.budget.revenue),
        ("cost", py_custom.budget.total_cost),
        ("result", py_custom.budget.operating_result),
        ("margin", py_custom.budget.margin_pct),
        ("breakEven", py_custom.budget.break_even_price),
        ("difference", py_custom.change_from_base),
    ):
        near(custom[js_key], py_val)
        count += 1
    return count


def verify_livestock(data) -> int:
    count = 0
    beef_py = feedlot_budget(
        heads_placed=100,
        heads_sold=99,
        days=100,
        initial_weight_kg=360,
        daily_gain_kg=1.5,
        carcass_yield_pct=55,
        purchase_price_per_head=3000,
        feed_cost_per_head_day=12,
        other_cost_per_head_day=2,
        other_lot_cost=10000,
        sale_price_per_arroba=280,
        sale_deduction_pct=1,
        animal_days=9950,
    )
    beef_js = data["beef"]
    for js_key, py_attr in (
        ("weight", "final_live_weight_kg_per_sold_head"),
        ("carcass", "carcass_kg_per_sold_head"),
        ("arrobas", "arrobas_sold"),
        ("exposure", "animal_days"),
        ("loss", "loss_pct"),
        ("feed", "feed_cost"),
        ("cost", "total_cost"),
        ("gross", "gross_revenue"),
        ("net", "net_revenue"),
        ("result", "operating_result"),
        ("perHead", "result_per_placed_head"),
        ("margin", "margin_pct_of_net_revenue"),
        ("costArroba", "cost_per_sold_arroba"),
        ("breakEven", "break_even_gross_price_per_arroba"),
    ):
        near(beef_js[js_key], getattr(beef_py, py_attr))
        count += 1

    dairy_py = dairy_budget(
        days=30,
        average_lactating_cows=50,
        liters_produced=30000,
        liters_sold=29000,
        milk_price_per_liter=2.5,
        feed_cost=30000,
        other_cost=12000,
        fixed_cost=15000,
        other_revenue=2000,
    )
    dairy_js = data["dairy"]
    for js_key, py_attr in (
        ("perCow", "liters_produced_per_cow_day"),
        ("marketed", "marketed_pct"),
        ("soldPerDay", "liters_sold_per_day"),
        ("milkRevenue", "milk_revenue"),
        ("revenue", "total_revenue"),
        ("cost", "total_cost"),
        ("result", "operating_result"),
        ("margin", "margin_pct_of_total_revenue"),
        ("costLiter", "cost_per_liter_sold"),
        ("feedLiter", "feed_cost_per_liter_sold"),
        ("resultLiter", "result_per_liter_sold"),
        ("breakEven", "break_even_milk_price_per_liter"),
    ):
        near(dairy_js[js_key], getattr(dairy_py, py_attr))
        count += 1
    return count


IRR_STATUS_MAP = {"ok": "Calculada"}


def verify_investment(data) -> int:
    count = 0
    inv_py = evaluate_investment([-1000, 550, 605], 10)
    inv_js = data["inv"]
    for js_key, py_attr in (
        ("npv", "net_present_value"),
        ("irr", "internal_rate_of_return_pct"),
        ("payback", "simple_payback_periods"),
        ("discountedPayback", "discounted_payback_periods"),
        ("sustainedPayback", "sustained_simple_payback_periods"),
        ("sustainedDiscountedPayback", "sustained_discounted_payback_periods"),
        ("peakCashDeficit", "peak_cash_deficit"),
        ("peakCashDeficitPeriod", "peak_cash_deficit_period"),
        ("total", "final_cash_flow"),
    ):
        near(inv_js[js_key], getattr(inv_py, py_attr))
        count += 1
    assert inv_js["irrStatus"] == IRR_STATUS_MAP[inv_py.irr_status], (
        inv_js["irrStatus"],
        inv_py.irr_status,
    )
    count += 1
    assert len(inv_js["rows"]) == len(inv_py.rows)
    for js_row, py_row in zip(inv_js["rows"], inv_py.rows):
        for js_key, py_attr in (
            ("t", "period"),
            ("flow", "cash_flow"),
            ("present", "discounted_cash_flow"),
            ("cum", "cumulative_cash_flow"),
            ("dcum", "cumulative_discounted_cash_flow"),
        ):
            near(js_row[js_key], getattr(py_row, py_attr))
            count += 1

    for method_key, method_name in (("sac", "SAC"), ("price", "PRICE")):
        fin_py = financing_schedule(12000, 1, 12, method_name)
        fin_js = data[method_key]
        for js_key, py_attr in (
            ("method", "method"),
            ("interest", "total_interest"),
            ("total", "total_paid"),
        ):
            near(fin_js[js_key], getattr(fin_py, py_attr))
            count += 1
        assert len(fin_js["rows"]) == len(fin_py.installments)
        for js_row, py_row in zip(fin_js["rows"], fin_py.installments):
            for js_key, py_attr in (
                ("month", "month"),
                ("opening", "opening_balance"),
                ("amort", "amortization"),
                ("interest", "interest"),
                ("payment", "payment"),
                ("closing", "closing_balance"),
            ):
                near(js_row[js_key], getattr(py_row, py_attr))
                count += 1
    return count


def verify_dated_financing(data) -> int:
    expected = {
        "sac": financing_dated_schedule_csv(financing_schedule(24000, 1, 24, "SAC"),
                                             "2026-07", include_disbursement=True),
        "price": financing_dated_schedule_csv(financing_schedule(12000, 1, 12, "PRICE"),
                                               "2026-12", include_disbursement=False),
    }
    count = 0
    for key, csv in expected.items():
        assert data[key] == csv, (key, data[key], csv)
        count += 3 * (len(csv.splitlines()) - 1)
    return count


def recovery_oracle(balances):
    """Locate all crossings independently, using exact rational balances."""
    if balances[0] >= 0:
        return None, None
    crossings = [
        t - after / (after - before)
        for t, (before, after) in enumerate(zip(balances, balances[1:]), 1)
        if before < 0 <= after
    ]
    if not crossings:
        return None, None
    return crossings[0], crossings[-1] if balances[-1] >= 0 else None


def verify_recovery_cases():
    rng = Random(20261211)
    cases = []
    for _ in range(1000):
        flows = [rng.randint(-100000, 0) / 100]
        flows.extend(rng.randint(-100000, 170000) / 100 for _ in range(rng.randint(1, 36)))
        cases.append((flows, rng.choice([-99, -12.5, 0, 1.99, 10, 35, 10000])))
    cases.extend(([-100, 100 + rate], rate) for rate in range(1, 101))
    output = subprocess.check_output(
        ["node", str(ROOT / "tests/test_browser_investment.cjs"), "--recovery-cases"],
        input=json.dumps(cases), text=True, timeout=30,
    )
    for (flows, rate), web in zip(cases, json.loads(output), strict=True):
        amounts = [Fraction(str(v)) for v in flows]
        growth = 1 + Fraction(str(rate)) / 100
        nominal = list(accumulate(amounts))
        discounted = list(accumulate(v / growth**t for t, v in enumerate(amounts)))
        first, sustained = recovery_oracle(nominal)
        first_pv, sustained_pv = recovery_oracle(discounted)
        deficit = max(0, -min(nominal))
        expected = [nominal[-1], discounted[-1], first, first_pv, sustained, sustained_pv,
                    deficit, nominal.index(-deficit) if deficit else None]
        result = evaluate_investment(flows, rate)
        python = [result.final_cash_flow, result.net_present_value, result.simple_payback_periods,
                  result.discounted_payback_periods, result.sustained_simple_payback_periods,
                  result.sustained_discounted_payback_periods, result.peak_cash_deficit,
                  result.peak_cash_deficit_period]
        for engine, values in (("Python", python), ("browser", web)):
            for index, (value, target) in enumerate(zip(values, expected, strict=True)):
                if value is None or target is None:
                    match = value is target
                else:
                    match = math.isclose(float(value), float(target), rel_tol=1e-13, abs_tol=0)
                assert match, (engine, flows, rate, index, value, target)
    print(f"Investment recovery: {len(cases)} cases, 8 indicators, both engines verified.")


def verify_funded_investments():
    """Rebuild the dated owner cash flows from independent rational formulas."""
    rng = Random(7903)
    terms = [(100, 2.5, 12), (100.10, 1, 24), (102.60, 2.5, 1),
             (1290, 1.99, 4), (100, 0, 3), (24000, 1, 24), (100000, 100, 120)]
    for _ in range(93):
        terms.append((rng.randint(10000, 2000000) / 100,
                      rng.choice([0, 0.1, 1, 1.99, 2.5, 50]), rng.randint(1, 48)))
    cases = []
    for p, rate, n in terms:
        flows = [-120000] + [rng.randint(-10000, 1900000) / 100
                             for _ in range(min(120, n + 2))]
        for method in ("SAC", "PRICE"):
            cases.append((flows, p, rate, n, method))
    output = subprocess.check_output(
        ["node", str(ROOT / "tests/test_browser_investment.cjs"), "--funded-cases"],
        input=json.dumps(cases), text=True, timeout=30,
    )
    for case, result in zip(cases, json.loads(output, parse_float=Decimal), strict=True):
        flows, p, rate, n, method = case
        rows, asset_pv, owner_pv, total, peak, csv, theoretical = result
        principal, r = Fraction(str(p)), Fraction(str(rate)) / 100
        fixed = principal / sum((1 + r) ** -t for t in range(1, n + 1))
        loan = financing_schedule(p, rate, n, method)
        expected_total = fixed * n if method == "PRICE" else principal * (1 + r * (n + 1) / 2)
        for model_total in (loan.total_paid, theoretical):
            assert math.isclose(model_total, float(expected_total), rel_tol=1e-13)
        assert csv == financing_dated_schedule_csv(loan, "2026-12", include_disbursement=True)
        asset = [Fraction(str(v)) for v in flows]
        equity = []
        for t, (amount, row) in enumerate(zip(asset, rows, strict=True)):
            funding = principal if t == 0 else 0
            paid = 0
            if 1 <= t <= n:
                raw = fixed if method == "PRICE" else principal / n * (1 + (n - t + 1) * r)
                paid = Fraction(math.floor(raw * 100 + Fraction(1, 2)), 100)
            net = amount + funding - paid
            equity.append(net)
            year, month = divmod(11 + max(0, t - 1), 12)
            assert row["month"] == f"{2026+year}-{month+1:02d}" and row["t"] == t
            assert [Fraction(row[k]) for k in ("flow", "funding", "debt", "net")] == [
                amount, funding, paid, net
            ], (case, row)
        assert Fraction(total) == sum(equity)
        assert Fraction(peak) == max(0, -min(accumulate(equity)))
        for amounts, pct, actual in ((asset, 1, asset_pv), (equity, 2, owner_pv)):
            expected = sum(v * Fraction(100, 100 + pct) ** t for t, v in enumerate(amounts))
            assert math.isclose(actual, float(expected), rel_tol=1e-13)
    print(f"Financed investment: {len(cases)} schedules, dated CSV and equity flows verified.")


def verify_livestock_limits():
    """Check both sides of each quoted cent with exact, independent rational arithmetic."""
    rng = Random(20261213)
    cases = []
    for i in range(100):
        price = rng.randint(1, 30000) / 100
        change = rng.choice([-20, -10, 10, 20, 30, 50])
        sold = rng.randrange(101)
        beef = dict(placed=100, sold=sold, days=100, initial=350.5, gain=rng.randrange(250) / 100,
                    yieldPct=rng.randint(4500, 5800) / 100, exposure=rng.randint(sold * 100, 10000),
                    feed=rng.randint(0, 2000) / 100, other=2.12, buy=2600.25, fixed=8500.04,
                    price=price, deduction=rng.choice([0, 1.25, 100]))
        cases.append(("beef", beef, change))
        milk = dict(days=30, cows=50, produced=30000, sold=rng.randint(0, 3000000) / 100,
                    price=price / 100, feed=rng.randint(0, 3000000) / 100,
                    other=6000.02, otherRevenue=rng.randint(0, 40000))
        cases.append(("milk", dict(milk, fixed=9500.01), change))
        cases.append(("milkdetail", dict(milk, labor=6000, health=2000, reproduction=500,
                                         energy=1800.99, dep=5000, management=3500, opportunity=2000), change))
    output = subprocess.check_output(
        ["node", str(ROOT / "tests/test_browser_livestock.cjs"), "--limits"],
        input=json.dumps(cases), text=True, timeout=30,
    )
    results = json.loads(output.split("Limits: ")[-1])
    for (mode, inputs, change), result in zip(cases, results, strict=True):
        x = {k: Fraction(str(v)) for k, v in inputs.items()}
        feed = x["feed"]
        units = volume = x["sold"]
        if mode == "beef":
            units = x["exposure"]
            feed *= units
            carcass = (x["initial"] + x["gain"] * x["days"]) * x["yieldPct"] / 100
            volume *= carcass / 15 * (1 - x["deduction"] / 100)
            expense = x["placed"] * x["buy"] + units * x["other"] + x["fixed"] + feed
        else:
            expense = sum(x.get(k, 0) for k in ("labor", "health", "reproduction", "energy", "other",
                                                "dep", "management", "opportunity", "fixed")) + feed - x["otherRevenue"]
        required = expense + feed * change / 100
        if volume:
            cents = int(result["simulated"])
            assert cents >= 0 and cents * volume >= required * 100
            assert not cents or (cents - 1) * volume < required * 100
        else:
            assert result["simulated"] is None
        available = volume * x["price"] - expense + feed
        assert result["deficit"] == (available < 0)
        assert int(result["limit"]) == abs(math.floor(available * 100))
        if available >= 0 and units:
            assert int(result["perUnit"]) == math.floor(available * 100 / units)
        else:
            assert result["perUnit"] is None
        if feed:
            assert int(result["change"]) == math.floor((available / feed - 1) * 10000)
    print(f"Livestock: {len(cases)} exact price floors and feed ceilings verified.")


def main() -> None:
    total = (
        verify_budget(extract("test_browser_demo.cjs", "Core budget reference: "))
        + verify_livestock(extract("test_browser_livestock.cjs", "Core livestock reference: "))
        + verify_investment(extract("test_browser_investment.cjs", "Core investment reference: "))
        + verify_dated_financing(extract("test_browser_investment.cjs", "Dated fixed financing reference: "))
    )
    print(f"Python/JavaScript core parity: {total} fields agree.")
    verify_livestock_limits()
    verify_recovery_cases()
    verify_funded_investments()


if __name__ == "__main__":
    main()
