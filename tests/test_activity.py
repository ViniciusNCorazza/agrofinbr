"""Independent synthetic balances for dated activity imports and reserve limits."""
from contextlib import redirect_stdout
from decimal import Decimal as D
from io import StringIO
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from agrofinbr import (activity_impacts, analyze_project, apply_activity,
                       project_json, project_report_html)
from agrofinbr.cli import main

ZERO = "0.00"


def calendar(origin="leite", amount="80000.00", expense="50000.00"):
    months = [[f"{2026 + i // 12}-{i % 12 + 1:02d}", amount, expense] for i in range(6, 18)]
    return ["agrofinbr-activity-v1", origin, "BRL", months]


def farm():
    debt = [[ZERO] * 4 + ["392000.00" if i == 11 else ZERO, "350000.00" if not i else ZERO]
            for i in range(12)]
    sales = [["900000.00" if i == 5 else ZERO, "100000.00" if i < 5 else ZERO] + [ZERO] * 4
             for i in range(12)]
    return ["agrofinbr-project-v2", [["2026-07", "3000.00", "1000.00", ZERO, ZERO,
            [["safra", "activity", sales, ""], ["credito", "credit", debt, ZERO]]]], []]


class DatedActivityTests(unittest.TestCase):
    def test_cash_counterfactual_and_price_threshold(self):
        data = farm()
        base = analyze_project(data).periods[0]
        self.assertIsNone(activity_impacts(base)[0].maximum_receipts_drop_pct)
        adapted = apply_activity(data, base.start, json.dumps(calendar()))
        self.assertEqual(data, farm())
        report = analyze_project(adapted)
        period = report.periods[0]
        crop, milk = activity_impacts(period)
        self.assertEqual(base.base.maximum_reserve_shortfall, 148000)
        self.assertEqual(period.base.minimum_cash, 3000)
        self.assertEqual(period.base.closing_cash, 721000)
        self.assertEqual((crop.operating_net, milk.operating_net), (400000, 360000))
        self.assertEqual((crop.reserve_relief, milk.reserve_relief), (0, 148000))
        # Month five binds. 5 x 80,000 x 0.50% consumes exactly 2,000 of headroom.
        self.assertEqual((crop.maximum_receipts_drop_pct, milk.maximum_receipts_drop_pct),
                         (80, D("0.50")))
        for sale, gap in [("79600.00", 0), ("79592.00", 40)]:
            changed = apply_activity(adapted, base.start, json.dumps(calendar(amount=sale)), replace=True)
            self.assertEqual(analyze_project(changed).periods[0].base.maximum_reserve_shortfall, gap)
        self.assertIn("0,50%", project_report_html(report))

    def test_all_10001_price_steps_against_integer_ledger(self):
        # Original, ungrouped cash flows in cents. The synthetic receipts here
        # divide by 10,000 exactly, so this oracle does not need any rounding.
        plan = apply_activity(farm(), "2026-07", json.dumps(calendar()))
        impacts = activity_impacts(analyze_project(plan).periods[0])
        for item in impacts:
            maximum = -1
            for reduction in range(10001):
                cash = 300_000
                for month in range(1, 13):
                    milk = 8_000_000 - (800 * reduction if item.code == "leite" else 0)
                    crop = 90_000_000 - (9000 * reduction if item.code == "safra" else 0)
                    cash += milk - 5_000_000
                    cash += crop if month == 6 else 0
                    cash -= 10_000_000 if month <= 5 else 0
                    cash += 35_000_000 if month == 1 else 0
                    cash -= 39_200_000 if month == 12 else 0
                    if cash < 100_000:
                        break
                else:
                    maximum = reduction
            self.assertEqual(maximum, item.maximum_receipts_drop_pct * 100)

    def test_replacement_scope_dates_and_limits(self):
        data = farm()
        text = json.dumps(calendar())
        updated = apply_activity(data, "2026-07", text)
        self.assertEqual(apply_activity(updated, "2026-07", text, replace=True), updated)
        with self.assertRaises(ValueError):
            apply_activity(updated, "2026-07", text)
        for i, bad in [(0, "v0"), (1, "credit"), (2, "USD"), (3, [])]:
            payload = calendar()
            payload[i] = bad
            with self.assertRaises(ValueError):
                apply_activity(data, "2026-07", json.dumps(payload))
        for i, bad in [(0, "2026-01"), (1, 1), (1, "-0.01"), (2, "1.234"), (1, "1000000000000.00")]:
            payload = calendar()
            payload[3][5][i] = bad
            with self.assertRaises(ValueError):
                apply_activity(data, "2026-07", json.dumps(payload))
        data[1][0][5][1][0] = "leite"
        with self.assertRaises(ValueError):
            apply_activity(data, "2026-07", text, replace=True)
        with self.assertRaises(ValueError):
            apply_activity(data, "2026-07", text, suffix="../")
        self.assertEqual(apply_activity(data, "2026-07", text, suffix="2")[1][0][5][-1][0], "leite_2")

    def test_cent_rounding_no_sales_and_opening(self):
        for sales, reserve, expected in [("0.01", "0.00", 50), (ZERO, "0.00", None),
                                         ("0.01", "0.01", None), ("0.02", "0.00", 75)]:
            data = ["agrofinbr-project-v1", [["2026-07", ZERO, reserve, ZERO, ZERO, []]], []]
            result = apply_activity(data, "2026-07", json.dumps(calendar("corte", sales, "0.01")))
            self.assertEqual(len(result[1][0][5][0]), 3)
            x, = activity_impacts(analyze_project(result).periods[0])
            self.assertEqual(x.maximum_receipts_drop_pct, expected)

    def test_cli(self):
        with TemporaryDirectory() as folder:
            base, addon = Path(folder)/"base.json", Path(folder)/"milk.json"
            base.write_text(project_json(farm()), encoding="utf-8")
            addon.write_text(json.dumps(calendar()), encoding="utf-8")
            output = StringIO()
            with redirect_stdout(output):
                self.assertEqual(main(["apply-activity", str(base), "2026-07", str(addon)]), 0)
            self.assertEqual(json.loads(output.getvalue()), apply_activity(farm(), "2026-07", addon.read_text()))
