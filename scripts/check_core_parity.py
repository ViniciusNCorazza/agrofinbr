"""Cross-language parity checks for core budget, livestock, and investment pages."""
from decimal import Decimal
import json
import math
from pathlib import Path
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


def main() -> None:
    total = (
        verify_budget(extract("test_browser_demo.cjs", "Core budget reference: "))
        + verify_livestock(extract("test_browser_livestock.cjs", "Core livestock reference: "))
        + verify_investment(extract("test_browser_investment.cjs", "Core investment reference: "))
        + verify_dated_financing(extract("test_browser_investment.cjs", "Dated fixed financing reference: "))
    )
    print(f"Python/JavaScript core parity: {total} fields agree.")


if __name__ == "__main__":
    main()
