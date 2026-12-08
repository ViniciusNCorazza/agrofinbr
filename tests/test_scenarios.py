import json
import unittest
from contextlib import redirect_stdout
from decimal import Decimal
from io import StringIO
from agrofinbr import Scenario, stress_test, scenario_html
from agrofinbr.cli import main

D = Decimal


class StressTests(unittest.TestCase):
    def test_default_scenarios(self):
        rows = stress_test(1000, 120, 75, 20000)
        self.assertEqual(len(rows), 5)
        self.assertEqual(rows[0].budget.operating_result, D(25000))
        self.assertEqual(rows[1].budget.operating_result, D(7000))
        self.assertEqual(rows[2].budget.operating_result, D(13750))
        self.assertEqual(rows[3].budget.operating_result, D(-8400))
        self.assertEqual(rows[3].change_from_base, D(-33400))

    def test_custom_shock_uses_independent_base(self):
        a, b, c = stress_test(100, 10, 4, 100, [
            Scenario("one", price_change_pct=-50),
            Scenario("two", price_change_pct=10)])
        self.assertEqual(b.price, D(5))
        self.assertEqual(c.price, D(11))
        self.assertEqual(c.budget.operating_result, D(600))

    def test_total_loss(self):
        row = stress_test(100, 10, 4, 100, [Scenario("lost", quantity_change_pct=-100)])[1]
        self.assertEqual(row.quantity, 0)
        self.assertEqual(row.budget.operating_result, -100)
        self.assertIsNone(row.budget.margin_pct)

    def test_invalid_scenario(self):
        for s in (Scenario("Base"), Scenario(" "), Scenario("bad", price_change_pct=-101),
                  Scenario("bad", price_change_pct="NaN")):
            with self.subTest(s=s), self.assertRaises(ValueError):
                stress_test(100, 10, 4, 100, [s])

    def test_duplicate_casefold(self):
        with self.assertRaises(ValueError):
            stress_test(100, 10, 4, 100, [Scenario("A"), Scenario(" a ")])

    def test_html_escapes_and_has_no_external_resources(self):
        rows = stress_test(100, 10, 4, 100, [Scenario("<script>alert(1)</script>")])
        html = scenario_html(rows)
        self.assertIn("&lt;script&gt;", html)
        self.assertNotIn("<script>", html)
        self.assertIn("script-src 'none'", html)
        self.assertIn("connect-src 'none'", html)
        self.assertIn("form-action 'none'", html)
        self.assertNotIn("https://", html)
        self.assertIn("<table>", html)

    def test_zero_result_chart(self):
        self.assertIn("width:0.000000%", scenario_html(stress_test(0, 0, 0, 0, [])))
        with self.assertRaises(ValueError):
            scenario_html([])

    def test_cli_json_and_html(self):
        args = ["stress", "1000", "120", "75", "20000"]
        with redirect_stdout(StringIO()) as out:
            self.assertEqual(main(args), 0)
        self.assertEqual(json.loads(out.getvalue())[0]["budget"]["operating_result"], "25000")
        with redirect_stdout(StringIO()) as out:
            self.assertEqual(main(args + ["--html"]), 0)
        self.assertTrue(out.getvalue().startswith("<!doctype html>"))
