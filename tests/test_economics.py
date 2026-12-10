import json
import os
import subprocess
import sys
import unittest
from contextlib import redirect_stdout, redirect_stderr
from decimal import Decimal as D
from io import StringIO
from pathlib import Path
import agrofinbr
from agrofinbr import (economic_budget, partial_budget,
                       economics_report_html, partial_budget_report_html,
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

    def test_economics_report_html_and_validation(self):
        with_qty = economic_budget(
            500000, 330000, administrative_expenses=15000, working_capital_interest=5000,
            depreciation=45000, management_remuneration=25000,
            own_fixed_capital_opportunity=18000, own_working_capital_opportunity=7000,
            land_opportunity=15000, quantity=10000,
        )
        html = economics_report_html(with_qty)
        self.assertIn("default-src 'none'; style-src 'unsafe-inline'; object-src 'none'; base-uri 'none'; form-action 'none'", html)
        self.assertIn('id="chart-key"', html)
        self.assertIn('id="chart-scale"', html)
        self.assertIn('id="economics-chart"', html)
        self.assertIn("R$ 40.000,00", html)
        self.assertIn("8,00%", html)
        self.assertIn("R$ 46,00", html)
        self.assertIn("bar loss", html)

        no_rev = economic_budget(0, 100)
        nr_html = economics_report_html(no_rev)
        self.assertIn("Não aplicável", nr_html)
        self.assertNotIn("Quantidade", nr_html)

        zero_b = economic_budget(0, 0)
        z_html = economics_report_html(zero_b, title='Safra <script>alert(1)</script>')
        self.assertIn("Todos os resultados são R$ 0,00.", z_html)
        self.assertIn("&lt;script&gt;alert(1)&lt;/script&gt;", z_html)
        self.assertNotIn("<script>", z_html)

        with self.assertRaises(ValueError):
            economics_report_html("not-economics")
        for bad_title in ("", "  ", "bad\ntitle", "x" * 141, 123):
            with self.subTest(bad_title=bad_title), self.assertRaises(ValueError):
                economics_report_html(with_qty, title=bad_title)

    def test_partial_budget_report_html_and_validation(self):
        pos = partial_budget(20000, 10000, 18000, 5000)
        pos_html = partial_budget_report_html(pos)
        self.assertIn("default-src 'none'; style-src 'unsafe-inline'; object-src 'none'; base-uri 'none'; form-action 'none'", pos_html)
        self.assertIn('id="partial-budget-chart"', pos_html)
        self.assertIn("Incremento positivo", pos_html)
        self.assertIn("R$ 7.000,00", pos_html)
        self.assertIn("bar loss", pos_html)

        neg = partial_budget(0, 500, 700, 200)
        self.assertIn("Incremento negativo", partial_budget_report_html(neg))

        zero_p = partial_budget()
        z_html = partial_budget_report_html(zero_p, title='Ajuste <script>alert(1)</script>')
        self.assertIn("Neutro (R$ 0,00)", z_html)
        self.assertIn("Todos os resultados são R$ 0,00.", z_html)
        self.assertIn("&lt;script&gt;alert(1)&lt;/script&gt;", z_html)
        self.assertNotIn("<script>", z_html)

        with self.assertRaises(ValueError):
            partial_budget_report_html("not-partial")
        for bad_title in ("", "  ", "bad\ntitle", "x" * 141, 123):
            with self.subTest(bad_title=bad_title), self.assertRaises(ValueError):
                partial_budget_report_html(pos, title=bad_title)

    def test_economics_and_partial_cli_html_and_errors(self):
        env = {**os.environ, "PYTHONUTF8": "0"}
        env.setdefault("PYTHONPATH", str(Path(agrofinbr.__file__).resolve().parents[1]))
        env.pop("PYTHONIOENCODING", None)

        econ_args = [
            sys.executable, "-m", "agrofinbr", "economics", "500000", "330000",
            "--depreciation", "45000", "--quantity", "10000",
        ]
        econ_proc = subprocess.run(
            econ_args + ["--html", "--title", "Custo Soja 2026"],
            env=env, capture_output=True, timeout=15,
        )
        self.assertEqual(econ_proc.returncode, 0, econ_proc.stderr.decode("utf-8", "replace"))
        econ_out = econ_proc.stdout.decode("utf-8")
        self.assertIn("Custo Soja 2026", econ_out)
        self.assertIn("R$ 125.000,00", econ_out)

        econ_err = subprocess.run(econ_args + ["--title", "Sem HTML"], env=env, capture_output=True, timeout=15)
        self.assertNotEqual(econ_err.returncode, 0)
        self.assertIn("--title requires --html", econ_err.stderr.decode("utf-8", "replace"))

        part_args = [sys.executable, "-m", "agrofinbr", "partial-budget", "20000", "10000", "18000", "5000"]
        part_proc = subprocess.run(
            part_args + ["--html", "--title", "Troca Manejo"],
            env=env, capture_output=True, timeout=15,
        )
        self.assertEqual(part_proc.returncode, 0, part_proc.stderr.decode("utf-8", "replace"))
        part_out = part_proc.stdout.decode("utf-8")
        self.assertIn("Troca Manejo", part_out)
        self.assertIn("R$ 7.000,00", part_out)

        part_err = subprocess.run(part_args + ["--title", "Sem HTML"], env=env, capture_output=True, timeout=15)
        self.assertNotEqual(part_err.returncode, 0)
        self.assertIn("--title requires --html", part_err.stderr.decode("utf-8", "replace"))
