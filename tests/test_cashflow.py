import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from decimal import Decimal as D
import agrofinbr
from agrofinbr import CashMonth, budget_csv, cash_liquidity, liquidity_report_html, liquidity_stress


def seasonal():
    return [CashMonth(0, 1000, debt_service=500) for _ in range(5)] + [
        CashMonth(24000, 1000, debt_service=500)] + [
        CashMonth(0, 1000, debt_service=500) for _ in range(6)]


class CashFlowTests(unittest.TestCase):
    def test_positive_annual_coverage_but_cash_shortfall(self):
        r = cash_liquidity(seasonal(), 3000, 1000)
        self.assertEqual(r.receipts, 24000)
        self.assertEqual(r.operating_costs, 12000)
        self.assertEqual(r.debt_service, 6000)
        self.assertEqual(r.cash_before_debt, 12000)
        self.assertEqual(r.coverage_ratio, 2)
        self.assertEqual(r.closing_cash, 9000)
        self.assertEqual(r.minimum_cash, -4500)
        self.assertEqual(r.minimum_cash_month, 5)
        self.assertEqual(r.months_below_reserve, (2, 3, 4, 5))
        self.assertEqual(r.maximum_reserve_shortfall, 5500)
        self.assertEqual(r.required_opening_cash, 8500)

    def test_stress_changes_only_receipts_and_operating_costs(self):
        r = liquidity_stress(seasonal(), 3000, 1000)
        s = r["stress"]
        self.assertEqual(s.receipts, 19200)
        self.assertEqual(s.operating_costs, 13800)
        self.assertEqual(s.debt_service, 6000)
        self.assertEqual(s.coverage_ratio, D("0.9"))
        self.assertEqual(s.closing_cash, 2400)
        self.assertEqual(s.minimum_cash, -5250)
        self.assertEqual(s.required_opening_cash, 9250)

    def test_no_debt_is_undefined_coverage(self):
        r = cash_liquidity([CashMonth(0, 0)] * 12, 50, 100)
        self.assertIsNone(r.coverage_ratio)
        self.assertEqual(r.minimum_cash_month, 0)
        self.assertEqual(r.maximum_reserve_shortfall, 50)
        self.assertEqual(r.required_opening_cash, 100)
        self.assertEqual(r.months_below_reserve, tuple(range(1, 13)))

    def test_financing_inflow_is_not_income_for_coverage(self):
        r = cash_liquidity([CashMonth(100, 20, 10, 30, 50, 1000)] * 12)
        self.assertEqual(r.cash_before_debt, 480)
        self.assertEqual(r.cash_after_debt, -120)
        self.assertEqual(r.coverage_ratio, D("0.8"))
        self.assertEqual(r.closing_cash, 11880)
        self.assertEqual(r.minimum_cash_month, 0)

    def test_reserve_is_not_an_expense(self):
        r = cash_liquidity([CashMonth(100, 50, debt_service=10)] * 12, 0, 1000)
        self.assertEqual(r.closing_cash, 480)
        self.assertEqual(r.maximum_reserve_shortfall, 1000)
        self.assertEqual(r.required_opening_cash, 1000)

    def test_negative_coverage_and_no_auto_funding(self):
        r = cash_liquidity([CashMonth(0, 20, debt_service=10)] * 12)
        self.assertEqual(r.coverage_ratio, -2)
        self.assertEqual(r.closing_cash, -360)
        self.assertEqual(r.required_opening_cash, 360)
        self.assertEqual(r.financing_inflows, 0)

    def test_month_rows_reconcile(self):
        r = cash_liquidity(seasonal(), 3000, 1000)
        self.assertEqual(r.rows[0].opening_cash, 3000)
        for before, after in zip(r.rows, r.rows[1:]):
            self.assertEqual(before.closing_cash, after.opening_cash)
        for row in r.rows:
            self.assertEqual(row.opening_cash + row.net_cash_flow, row.closing_cash)
        self.assertEqual(sum(x.net_cash_flow for x in r.rows) + r.opening_cash, r.closing_cash)

    def test_invalid_inputs(self):
        for data in ([], seasonal()[:11], seasonal()+[CashMonth(0, 0)],
                     [CashMonth(-1, 0)]*12, [CashMonth("NaN", 0)]*12,
                     [CashMonth(0, "1e19")]*12, [1]*12):
            with self.subTest(data=data), self.assertRaises(ValueError):
                cash_liquidity(data)
        for shock in (-101, "NaN", 1001):
            with self.assertRaises(ValueError):
                liquidity_stress(seasonal(), receipts_change_pct=shock)

    def test_iterator_and_decimal_inputs(self):
        r = cash_liquidity((CashMonth("0.20", "0.10", debt_service="0.05")
                            for _ in range(12)), "0.10")
        self.assertEqual(r.closing_cash, D("0.70"))
        self.assertEqual(r.coverage_ratio, 2)

    def test_liquidity_report_html_base_stress_zero_and_validation(self):
        reps = liquidity_stress(seasonal(), 3000, 1000)
        dual_html = liquidity_report_html(reps["base"], reps["stress"])
        self.assertIn("default-src 'none'; style-src 'unsafe-inline'; object-src 'none'; base-uri 'none'; form-action 'none'", dual_html)
        self.assertIn('id="chart-key"', dual_html)
        self.assertIn('id="chart-scale"', dual_html)
        self.assertIn('id="liquidity-chart"', dual_html)
        self.assertIn("R$ 9.000,00", dual_html)
        self.assertIn("R$ 2.400,00", dual_html)
        self.assertIn("bar loss", dual_html)

        single_no_debt = cash_liquidity([CashMonth(0, 0)] * 12, 0, 0)
        single_html = liquidity_report_html(single_no_debt, title='Liquidez <script>alert(1)</script>')
        self.assertIn("Todos os resultados são R$ 0,00.", single_html)
        self.assertIn("Não aplicável", single_html)
        self.assertNotIn("Estresse", single_html)
        self.assertIn("&lt;script&gt;alert(1)&lt;/script&gt;", single_html)
        self.assertNotIn("<script>", single_html)

        dual_zero = liquidity_report_html(single_no_debt, single_no_debt)
        self.assertIn("Todos os saldos são R$ 0,00.", dual_zero)

        with self.assertRaises(ValueError):
            liquidity_report_html("not-a-report")
        with self.assertRaises(ValueError):
            liquidity_report_html(reps["base"], "not-stress")
        for bad_title in ("", "  ", "bad\ntitle", "x" * 141, 123):
            with self.subTest(bad_title=bad_title), self.assertRaises(ValueError):
                liquidity_report_html(reps["base"], title=bad_title)

    def test_liquidity_cli_html_and_errors(self):
        env = {**os.environ, "PYTHONUTF8": "0"}
        env.setdefault("PYTHONPATH", str(Path(agrofinbr.__file__).resolve().parents[1]))
        env.pop("PYTHONIOENCODING", None)
        with tempfile.TemporaryDirectory() as tmpdir:
            csv_path = Path(tmpdir) / "budget.csv"
            csv_path.write_text(budget_csv(seasonal()), encoding="utf-8", newline="")

            html_proc = subprocess.run(
                [sys.executable, "-m", "agrofinbr", "liquidity", str(csv_path), "--opening-cash", "3000", "--reserve", "1000", "--html", "--title", "Safra Caixa 2026"],
                env=env, capture_output=True, timeout=15,
            )
            self.assertEqual(html_proc.returncode, 0, html_proc.stderr.decode("utf-8", "replace"))
            html_out = html_proc.stdout.decode("utf-8")
            self.assertIn("Safra Caixa 2026", html_out)
            self.assertIn("R$ 9.000,00", html_out)
            self.assertIn("R$ 2.400,00", html_out)

            title_err = subprocess.run(
                [sys.executable, "-m", "agrofinbr", "liquidity", str(csv_path), "--title", "Sem HTML"],
                env=env, capture_output=True, timeout=15,
            )
            self.assertNotEqual(title_err.returncode, 0)
            self.assertIn("--title requires --html", title_err.stderr.decode("utf-8", "replace"))

            mutex_err = subprocess.run(
                [sys.executable, "-m", "agrofinbr", "liquidity", str(csv_path), "--csv", "--html"],
                env=env, capture_output=True, timeout=15,
            )
            self.assertNotEqual(mutex_err.returncode, 0)
