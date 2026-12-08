import json
import unittest
from contextlib import redirect_stdout, redirect_stderr
from decimal import Decimal as D
from io import StringIO
from agrofinbr import (economic_budget, partial_budget,
                       straight_line_depreciation, capital_opportunity_cost)
from agrofinbr.cli import main


class EconomicsTests(unittest.TestCase):
    def test_cost_layers_and_margins(self):
        r = economic_budget(500000, 330000, administrative_expenses=15000,
                            working_capital_interest=5000, depreciation=45000,
                            management_remuneration=25000,
                            own_fixed_capital_opportunity=18000,
                            own_working_capital_opportunity=7000, land_opportunity=15000,
                            quantity=10000)
        self.assertEqual((r.coe, r.cot, r.ct), (350000, 420000, 460000))
        self.assertEqual((r.gross_margin, r.net_margin, r.economic_profit),
                         (150000, 80000, 40000))
        self.assertEqual(r.economic_margin_pct, 8)
        self.assertEqual((r.coe_per_unit, r.cot_per_unit, r.ct_per_unit), (35, 42, 46))

    def test_cash_margin_can_mask_economic_loss(self):
        r = economic_budget(100000, 70000, depreciation=20000,
                            management_remuneration=15000, land_opportunity=10000)
        self.assertEqual(r.gross_margin, 30000)
        self.assertEqual(r.net_margin, -5000)
        self.assertEqual(r.economic_profit, -15000)

    def test_missing_denominators(self):
        for q in (None, 0):
            r = economic_budget(0, 100, quantity=q)
            self.assertIsNone(r.economic_margin_pct)
            self.assertIsNone(r.ct_per_unit)
            self.assertEqual(r.economic_profit, -100)

    def test_decimal_precision(self):
        r = economic_budget("0.30", "0.10", depreciation="0.05",
                            own_fixed_capital_opportunity="0.05", quantity="2")
        self.assertEqual(r.economic_profit, D("0.10"))
        self.assertEqual(r.ct_per_unit, D("0.10"))

    def test_depreciation(self):
        self.assertEqual(straight_line_depreciation(200000, 20000, 10), 18000)
        self.assertEqual(straight_line_depreciation(200000, 20000, 10, period_years=".5"), 9000)
        self.assertEqual(straight_line_depreciation(100, 100, 5), 0)

    def test_capital_cost(self):
        self.assertEqual(capital_opportunity_cost(300000, 6), 18000)
        self.assertEqual(capital_opportunity_cost(300000, 6, period_years=".5"), 9000)
        self.assertEqual(capital_opportunity_cost(300000, 0), 0)

    def test_invalid_depreciation(self):
        for args in ((100, 110, 5), (100, 0, 0), (-1, 0, 1)):
            with self.assertRaises(ValueError):
                straight_line_depreciation(*args)
        for period in (0, 6):
            with self.assertRaises(ValueError):
                straight_line_depreciation(100, 0, 5, period_years=period)

    def test_invalid_capital_cost(self):
        for capital, rate, period in ((-1, 6, 1), (100, -1, 1), (100, 1001, 1),
                                       (100, 6, 0), (100, 6, 101)):
            with self.assertRaises(ValueError):
                capital_opportunity_cost(capital, rate, period_years=period)

    def test_invalid_budget(self):
        for value in (-1, "NaN", "Infinity", "1e19", "1e-13", True):
            with self.assertRaises(ValueError):
                economic_budget(value, 0)
            with self.assertRaises(ValueError):
                partial_budget(added_costs=value)
        with self.assertRaises(ValueError):
            economic_budget(100, 50, quantity=-1)

    def test_partial_budget_positive_and_negative(self):
        r = partial_budget(20000, 10000, 18000, 5000)
        self.assertEqual((r.benefits, r.burdens, r.incremental_result), (30000, 23000, 7000))
        self.assertEqual(partial_budget(0, 500, 700, 200).incremental_result, -400)
        self.assertEqual(partial_budget().incremental_result, 0)

    def test_partial_budget_reconciles_with_full_budget(self):
        a = economic_budget(100000, 70000, depreciation=5000)
        b = economic_budget(110000, 65000, depreciation=8000)
        delta = partial_budget(10000, 5000, 3000, 0)
        self.assertEqual(delta.incremental_result, b.economic_profit - a.economic_profit)

    def test_cli(self):
        with redirect_stdout(StringIO()) as out:
            self.assertEqual(main(["economics", "100000", "70000", "--depreciation", "20000",
                                   "--management-remuneration", "15000", "--land-opportunity", "10000"]), 0)
        self.assertEqual(D(json.loads(out.getvalue())["economic_profit"]), -15000)
        with redirect_stdout(StringIO()) as out:
            self.assertEqual(main(["partial-budget", "20000", "10000", "18000", "5000"]), 0)
        self.assertEqual(D(json.loads(out.getvalue())["incremental_result"]), 7000)
        with redirect_stdout(StringIO()) as out:
            self.assertEqual(main(["depreciation", "200000", "20000", "10", "--period-years", ".5"]), 0)
        self.assertEqual(D(json.loads(out.getvalue())["depreciation"]), 9000)
        with redirect_stdout(StringIO()) as out:
            self.assertEqual(main(["capital-cost", "300000", "6"]), 0)
        self.assertEqual(D(json.loads(out.getvalue())["opportunity_cost"]), 18000)
        with redirect_stderr(StringIO()), redirect_stdout(StringIO()):
            self.assertEqual(main(["economics", "-1", "0"]), 1)
