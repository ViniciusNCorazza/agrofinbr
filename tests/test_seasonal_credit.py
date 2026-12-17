import json
import os
import subprocess
import sys
import unittest
from contextlib import redirect_stdout
from decimal import Decimal as D
from io import StringIO
from pathlib import Path
import agrofinbr
from agrofinbr import seasonal_credit, financing_schedule, seasonal_credit_report_html
from agrofinbr.cli import main


class SeasonalTests(unittest.TestCase):
    def test_annual_installments(self):
        r=seasonal_credit(120000,10,12,12,3)
        self.assertEqual([x.month for x in r.payments],[12,24,36])
        self.assertEqual([x.payment for x in r.payments],[52000,48000,44000])
        self.assertEqual(r.total_interest,24000)
        self.assertEqual(r.total_paid,144000)
        self.assertEqual(r.payments[-1].closing_principal,0)

    def test_grace_interest_modes(self):
        a=seasonal_credit(120000,10,12,12,1)
        b=seasonal_credit(120000,10,12,12,1,grace_interest="monthly")
        self.assertEqual(a.payments[0].payment,132000)
        self.assertEqual(len(b.payments),12)
        self.assertTrue(all(x.amortization==0 for x in b.payments[:-1]))
        self.assertEqual(b.payments[-1].amortization,120000)
        self.assertLess(b.total_interest,a.total_interest)

    def test_exact_half_cent_reaches_cash_schedule_and_report(self):
        loan = seasonal_credit("100.04", 10, 12, 12, 12)
        self.assertEqual(loan.payments[7].payment, D("12.505"))
        dated = agrofinbr.seasonal_schedule_csv(loan, "2026-07", include_disbursement=True)
        self.assertIn("2034-06,12.51,0.00", dated)
        self.assertIn("R$ 12,51", seasonal_credit_report_html(loan))
        half_year = seasonal_credit("100.10", "10.25", 6, 6, 1)
        budget = agrofinbr.credit_cash_budget(half_year, release_month=1, include_disbursement=True)
        self.assertEqual(budget.debt_service_in_horizon, D("105.11"))
        self.assertEqual(half_year.payments[0].payment, D("105.105"))

    def test_zero_rate_and_regular_schedule(self):
        r=seasonal_credit(123,0,6,3,7)
        self.assertEqual(r.total_paid,123)
        self.assertEqual(r.payments[-1].closing_principal,0)
        self.assertAlmostEqual(sum(x.amortization for x in r.payments),123)
        a=seasonal_credit(1000,"12.6825030131969720661201",1,1,12)
        b=financing_schedule(1000,1,12,"SAC")
        for x,y in zip(a.payments,b.installments):
            self.assertAlmostEqual(x.payment,y.payment)

    def test_tiny_positive_annual_rate(self):
        for rate in ("1e-30", "1e-45"):
            with self.subTest(rate=rate):
                annual=seasonal_credit(120000,rate,12,12,1)
                self.assertEqual(annual.total_interest,D(120000)*D(rate)/100)
                monthly=seasonal_credit(120000,rate,1,1,1)
                self.assertGreater(monthly.total_interest,0)
                expected=D(120000)*D(rate)/1200
                self.assertLess(abs(monthly.total_interest/expected-1),D("1e-25"))
        self.assertEqual(seasonal_credit(120000,0,1,1,1).total_interest,0)

    def test_maximum_horizon_and_high_rate(self):
        r=seasonal_credit("1e12",100,60,12,46)
        self.assertEqual(r.payments[-1].month,600)
        self.assertEqual(r.payments[-1].closing_principal,0)
        self.assertEqual(r.payments[0].interest,D("31e12"))
        self.assertAlmostEqual(sum(p.amortization for p in r.payments),D("1e12"),places=2)
        self.assertTrue(all(p.payment>=p.amortization>0 for p in r.payments))
        with self.assertRaises(ValueError):
            seasonal_credit("1e12",100,60,12,47)

    def test_validation(self):
        for args in [(0,10,1,1,1),(100,101,1,1,1),(100,10,0,1,1),
                     (100,10,1,2,1),(100,10,1,12,120),(100,10,True,1,1)]:
            with self.assertRaises(ValueError): seasonal_credit(*args)
        with self.assertRaises(ValueError): seasonal_credit(100,10,1,1,1,grace_interest="bad")

    def test_cli(self):
        with redirect_stdout(StringIO()) as out:
            self.assertEqual(main(["seasonal-credit","120000","10","12","12","3"]),0)
        self.assertEqual(D(json.loads(out.getvalue())["total_paid"]),144000)

    def test_seasonal_credit_report_html_and_validation(self):
        at_first = seasonal_credit(120000, 10, 12, 12, 3)
        html = seasonal_credit_report_html(at_first)
        self.assertIn("default-src 'none'; style-src 'unsafe-inline'; object-src 'none'; base-uri 'none'; form-action 'none'", html)
        self.assertIn('id="chart-key"', html)
        self.assertIn('id="chart-scale"', html)
        self.assertIn('id="seasonal-credit-chart"', html)
        self.assertIn("Juros acumulados na 1ª parcela", html)
        self.assertIn("R$ 120.000,00", html)
        self.assertIn("R$ 24.000,00", html)
        self.assertIn("R$ 144.000,00", html)

        monthly = seasonal_credit(120000, 0, 3, 3, 2, grace_interest="monthly")
        m_html = seasonal_credit_report_html(monthly, title='Custeio <script>alert(1)</script>')
        self.assertIn("Juros mensais na carência", m_html)
        self.assertIn("0,00%", m_html)
        self.assertIn("R$ 0,00", m_html)
        self.assertIn("&lt;script&gt;alert(1)&lt;/script&gt;", m_html)
        self.assertNotIn("<script>", m_html)

        with self.assertRaises(ValueError):
            seasonal_credit_report_html("not-seasonal-credit")
        for bad_title in ("", "  ", "bad\ntitle", "x" * 141, 123):
            with self.subTest(bad_title=bad_title), self.assertRaises(ValueError):
                seasonal_credit_report_html(at_first, title=bad_title)

    def test_seasonal_credit_cli_html_and_errors(self):
        env = {**os.environ, "PYTHONUTF8": "0"}
        env.setdefault("PYTHONPATH", str(Path(agrofinbr.__file__).resolve().parents[1]))
        env.pop("PYTHONIOENCODING", None)

        args = [sys.executable, "-m", "agrofinbr", "seasonal-credit", "120000", "10", "12", "12", "3"]
        proc = subprocess.run(args + ["--html", "--title", "Custeio Sazonal 2026"], env=env, capture_output=True, timeout=15)
        self.assertEqual(proc.returncode, 0, proc.stderr.decode("utf-8", "replace"))
        out = proc.stdout.decode("utf-8")
        self.assertIn("Custeio Sazonal 2026", out)
        self.assertIn("R$ 144.000,00", out)

        err = subprocess.run(args + ["--title", "Sem HTML"], env=env, capture_output=True, timeout=15)
        self.assertNotEqual(err.returncode, 0)
        self.assertIn("--title requires --html", err.stderr.decode("utf-8", "replace"))
