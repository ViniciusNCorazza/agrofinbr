import json
import os
from pathlib import Path
import subprocess
import sys
import unittest
from contextlib import redirect_stdout
from decimal import Decimal as D, localcontext
from io import StringIO

import agrofinbr
from agrofinbr import feedlot_budget, dairy_budget, feedlot_report_html, dairy_report_html
from agrofinbr.cli import main

BEEF = dict(heads_placed=100, heads_sold=99, days=100, initial_weight_kg=360,
            daily_gain_kg="1.5", carcass_yield_pct=55, purchase_price_per_head=3000,
            feed_cost_per_head_day=12, other_cost_per_head_day=2, other_lot_cost=10000,
            sale_price_per_arroba=280, sale_deduction_pct=1, animal_days=9950)
DAIRY = dict(days=30, average_lactating_cows=50, liters_produced=30000,
             liters_sold=29000, milk_price_per_liter="2.50", feed_cost=30000,
             other_cost=12000, fixed_cost=15000, other_revenue=2000)


class LivestockTests(unittest.TestCase):
    def test_feedlot_units_and_totals(self):
        b = feedlot_budget(**BEEF)
        self.assertEqual(b.final_live_weight_kg_per_sold_head, D(510))
        self.assertEqual(b.carcass_kg_per_sold_head, D("280.5"))
        self.assertEqual(b.arrobas_sold, D("1851.3"))
        self.assertEqual(b.purchase_cost, D(300000))
        self.assertEqual(b.feed_cost, D(119400))
        self.assertEqual(b.other_variable_cost, D(19900))
        self.assertEqual(b.total_cost, D(449300))
        self.assertEqual(b.gross_revenue, D(518364))
        self.assertEqual(b.sale_deductions, D("5183.64"))
        self.assertEqual(b.operating_result, D("63880.36"))
        self.assertEqual(b.loss_pct, D(1))
        with localcontext() as ctx:
            ctx.prec = 40
            self.assertEqual(b.cost_per_sold_arroba, b.total_cost / b.arrobas_sold)
            self.assertEqual(b.break_even_gross_price_per_arroba, b.total_cost / (b.arrobas_sold * D(".99")))

    def test_feedlot_default_exposure(self):
        b = feedlot_budget(**(BEEF | {"animal_days": None}))
        self.assertEqual(b.animal_days, 10000)
        self.assertEqual(b.feed_cost, D(120000))
        self.assertEqual(b.operating_result, D("63180.36"))

    def test_feedlot_no_sales(self):
        b = feedlot_budget(**(BEEF | {"heads_sold": 0, "animal_days": 5000}))
        self.assertEqual(b.arrobas_sold, 0)
        self.assertEqual(b.operating_result, -b.total_cost)
        self.assertIsNone(b.cost_per_sold_arroba)
        self.assertIsNone(b.break_even_gross_price_per_arroba)
        self.assertIsNone(b.margin_pct_of_net_revenue)

    def test_feedlot_full_deductions(self):
        b = feedlot_budget(**(BEEF | {"sale_deduction_pct": 100}))
        self.assertEqual(b.net_revenue, 0)
        self.assertIsNone(b.break_even_gross_price_per_arroba)

    def test_feedlot_rejects_inconsistent_input(self):
        for change in ({"heads_sold": 101}, {"heads_placed": True}, {"days": 0},
                       {"animal_days": 9899}, {"animal_days": 10001},
                       {"carcass_yield_pct": 101}, {"carcass_yield_pct": 0},
                       {"initial_weight_kg": 0}, {"daily_gain_kg": -1},
                       {"sale_deduction_pct": -1}, {"feed_cost_per_head_day": "NaN"}):
            with self.subTest(change=change), self.assertRaises(ValueError):
                feedlot_budget(**(BEEF | change))

    def test_dairy_totals_and_denominators(self):
        m = dairy_budget(**DAIRY)
        self.assertEqual(m.liters_produced_per_cow_day, 20)
        with localcontext() as ctx:
            ctx.prec = 40
            self.assertEqual(m.liters_sold_per_day, D(29000) / 30)
            self.assertEqual(m.marketed_pct, D(29000) / 30000 * 100)
            self.assertEqual(m.milk_revenue, 72500)
            self.assertEqual(m.total_cost, 57000)
            self.assertEqual(m.operating_result, 17500)
            self.assertEqual(m.cost_per_liter_sold, D(57000) / 29000)
            self.assertEqual(m.break_even_milk_price_per_liter, D(55000) / 29000)

    def test_dairy_other_revenue_covers_cost(self):
        m = dairy_budget(**(DAIRY | {"other_revenue": 60000}))
        self.assertEqual(m.break_even_milk_price_per_liter, 0)

    def test_dairy_no_sales(self):
        m = dairy_budget(**(DAIRY | {"liters_sold": 0}))
        self.assertEqual(m.liters_produced_per_cow_day, 20)
        self.assertEqual(m.operating_result, -55000)
        self.assertIsNone(m.cost_per_liter_sold)
        self.assertIsNone(m.break_even_milk_price_per_liter)
        m = dairy_budget(**(DAIRY | {"liters_sold": 0, "liters_produced": 0, "average_lactating_cows": 0, "other_revenue": 0}))
        self.assertIsNone(m.liters_produced_per_cow_day)
        self.assertIsNone(m.marketed_pct)
        self.assertIsNone(m.margin_pct_of_total_revenue)

    def test_dairy_rejects_inconsistent_input(self):
        for change in ({"liters_sold": 30001}, {"average_lactating_cows": 0}, {"days": False},
                       {"milk_price_per_liter": "-1"}, {"feed_cost": "Infinity"}):
            with self.subTest(change=change), self.assertRaises(ValueError):
                dairy_budget(**(DAIRY | change))

    def test_cli_dairy(self):
        args = ["dairy","30","50","30000","29000","2.50","30000","12000","15000","--other-revenue","2000"]
        with redirect_stdout(StringIO()) as out:
            self.assertEqual(main(args), 0)
        self.assertEqual(D(json.loads(out.getvalue())["operating_result"]), 17500)

    def test_cli_feedlot(self):
        args = ["feedlot","100","99","100","360","1.5","55","3000","12","2","10000","280",
                "--sale-deduction-pct","1","--animal-days","9950"]
        with redirect_stdout(StringIO()) as out:
            self.assertEqual(main(args), 0)
        self.assertEqual(D(json.loads(out.getvalue())["operating_result"]), D("63880.36"))

    def test_feedlot_report_html_and_validation(self):
        ok_res = feedlot_budget(**BEEF)
        html = feedlot_report_html(ok_res)
        self.assertIn("default-src 'none'; style-src 'unsafe-inline'; object-src 'none'; base-uri 'none'; form-action 'none'", html)
        self.assertIn('id="chart-key"', html)
        self.assertIn('id="chart-scale"', html)
        self.assertIn('id="feedlot-chart"', html)
        self.assertIn("R$ 63.880,36", html)
        self.assertIn("1.851,30 @", html)
        self.assertIn("bar loss", html)

        no_sales = feedlot_budget(**(BEEF | {"heads_sold": 0, "animal_days": 5000}))
        ns_html = feedlot_report_html(no_sales)
        self.assertIn("Não aplicável", ns_html)

        zero_res = feedlot_budget(
            heads_placed=10, heads_sold=0, days=10, initial_weight_kg=300,
            daily_gain_kg=0, carcass_yield_pct=50, purchase_price_per_head=0,
            feed_cost_per_head_day=0, other_cost_per_head_day=0, other_lot_cost=0,
            sale_price_per_arroba=0,
        )
        zero_html = feedlot_report_html(zero_res, title='Boi <script>alert(1)</script>')
        self.assertIn("Todos os resultados são R$ 0,00.", zero_html)
        self.assertIn("&lt;script&gt;alert(1)&lt;/script&gt;", zero_html)
        self.assertNotIn("<script>", zero_html)

        with self.assertRaises(ValueError):
            feedlot_report_html("not-feedlot")
        for bad_title in ("", "  ", "bad\ntitle", "x" * 141, 123):
            with self.subTest(bad_title=bad_title), self.assertRaises(ValueError):
                feedlot_report_html(ok_res, title=bad_title)

    def test_dairy_report_html_and_validation(self):
        ok_res = dairy_budget(**DAIRY)
        html = dairy_report_html(ok_res)
        self.assertIn("default-src 'none'; style-src 'unsafe-inline'; object-src 'none'; base-uri 'none'; form-action 'none'", html)
        self.assertIn('id="chart-key"', html)
        self.assertIn('id="chart-scale"', html)
        self.assertIn('id="dairy-chart"', html)
        self.assertIn("R$ 17.500,00", html)
        self.assertIn("30.000,00 L / 29.000,00 L", html)
        self.assertIn("bar loss", html)

        zero_res = dairy_budget(
            days=30, average_lactating_cows=0, liters_produced=0, liters_sold=0,
            milk_price_per_liter=0, feed_cost=0, other_cost=0, fixed_cost=0, other_revenue=0,
        )
        zero_html = dairy_report_html(zero_res, title='Leite <script>alert(1)</script>')
        self.assertIn("Todos os resultados são R$ 0,00.", zero_html)
        self.assertIn("Não aplicável", zero_html)
        self.assertIn("&lt;script&gt;alert(1)&lt;/script&gt;", zero_html)
        self.assertNotIn("<script>", zero_html)

        with self.assertRaises(ValueError):
            dairy_report_html("not-dairy")
        for bad_title in ("", "  ", "bad\ntitle", "x" * 141, 123):
            with self.subTest(bad_title=bad_title), self.assertRaises(ValueError):
                dairy_report_html(ok_res, title=bad_title)

    def test_livestock_cli_html_and_errors(self):
        env = {**os.environ, "PYTHONUTF8": "0"}
        env.setdefault("PYTHONPATH", str(Path(agrofinbr.__file__).resolve().parents[1]))
        env.pop("PYTHONIOENCODING", None)

        beef_args = [
            sys.executable, "-m", "agrofinbr", "feedlot",
            "100", "99", "100", "360", "1.5", "55", "3000", "12", "2", "10000", "280",
            "--sale-deduction-pct", "1", "--animal-days", "9950",
        ]
        beef_proc = subprocess.run(
            beef_args + ["--html", "--title", "Lote Boi 2026"],
            env=env, capture_output=True, timeout=15,
        )
        self.assertEqual(beef_proc.returncode, 0, beef_proc.stderr.decode("utf-8", "replace"))
        beef_out = beef_proc.stdout.decode("utf-8")
        self.assertIn("Lote Boi 2026", beef_out)
        self.assertIn("R$ 63.880,36", beef_out)

        beef_err = subprocess.run(beef_args + ["--title", "Sem HTML"], env=env, capture_output=True, timeout=15)
        self.assertNotEqual(beef_err.returncode, 0)
        self.assertIn("--title requires --html", beef_err.stderr.decode("utf-8", "replace"))

        dairy_args = [
            sys.executable, "-m", "agrofinbr", "dairy",
            "30", "50", "30000", "29000", "2.50", "30000", "12000", "15000", "--other-revenue", "2000",
        ]
        dairy_proc = subprocess.run(
            dairy_args + ["--html", "--title", "Ordenha Mês 2026"],
            env=env, capture_output=True, timeout=15,
        )
        self.assertEqual(dairy_proc.returncode, 0, dairy_proc.stderr.decode("utf-8", "replace"))
        dairy_out = dairy_proc.stdout.decode("utf-8")
        self.assertIn("Ordenha Mês 2026", dairy_out)
        self.assertIn("R$ 17.500,00", dairy_out)

        dairy_err = subprocess.run(dairy_args + ["--title", "Sem HTML"], env=env, capture_output=True, timeout=15)
        self.assertNotEqual(dairy_err.returncode, 0)
        self.assertIn("--title requires --html", dairy_err.stderr.decode("utf-8", "replace"))
