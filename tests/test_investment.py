import csv
import json
import os
from pathlib import Path
import subprocess
import sys
import unittest
from contextlib import redirect_stdout
from decimal import Decimal as D
from io import StringIO

import agrofinbr
from agrofinbr import (
    evaluate_investment,
    compare_investments,
    financing_schedule,
    loan_payment,
    investment_csv,
    financing_csv,
    investment_report_html,
    financing_report_html,
)
from agrofinbr.cli import main


class InvestmentTests(unittest.TestCase):
    def assertClose(self, actual, expected, places=8):
        self.assertAlmostEqual(float(actual), float(expected), places=places)

    def test_installment_exact_half_cents(self):
        for method, principal, rate, months, index, payment in (
            ("SAC", 100, "2.5", 12, 7, "9.375"),
            ("SAC", "100.10", 1, 24, 4, "5.005"),
            ("PRICE", "102.60", "2.5", 1, 0, "105.165"),
            ("PRICE", "0.05", 50, 2, 1, "0.045"),
        ):
            with self.subTest(method=method, principal=principal):
                loan = financing_schedule(principal, rate, months, method)
                self.assertEqual(loan.installments[index].payment, D(payment))

    def test_npv_includes_time_zero(self):
        r = evaluate_investment([-1000, 550, 605], 10)
        self.assertClose(r.net_present_value, 0)
        self.assertClose(r.internal_rate_of_return_pct, 10)
        self.assertEqual(r.irr_status, "ok")
        self.assertClose(r.simple_payback_periods, 1 + 450/605)
        self.assertClose(r.discounted_payback_periods, 2)
        self.assertEqual(r.final_cash_flow, 155)
        self.assertEqual(r.rows[0].discounted_cash_flow, -1000)
        self.assertClose(r.rows[1].discounted_cash_flow, 500)

    def test_positive_npv_and_negative_irr(self):
        r = evaluate_investment([-100, 80], -30)
        self.assertClose(r.internal_rate_of_return_pct, -20)
        self.assertClose(r.net_present_value, 80/.7 - 100)
        self.assertIsNone(r.simple_payback_periods)
        self.assertClose(r.discounted_payback_periods, .875)

    def test_zero_irr_and_recovery(self):
        r = evaluate_investment([-100, 50, 50], 0)
        self.assertEqual(r.internal_rate_of_return_pct, 0)
        self.assertEqual(r.net_present_value, 0)
        self.assertEqual(r.simple_payback_periods, 2)
        self.assertEqual(r.discounted_payback_periods, 2)

    def test_nonconventional_irr_not_invented(self):
        r = evaluate_investment([-100, 230, -132], 10)
        self.assertIsNone(r.internal_rate_of_return_pct)
        self.assertEqual(r.irr_status, "nonconventional_cash_flows")
        self.assertClose(r.simple_payback_periods, 100/230)
        self.assertEqual(r.final_cash_flow, -2)

    def test_no_initial_outflow(self):
        r = evaluate_investment([0, 100, -20], 0)
        self.assertEqual(r.irr_status, "no_initial_outflow")
        self.assertIsNone(r.simple_payback_periods)
        self.assertEqual(r.net_present_value, 80)

    def test_no_inflows(self):
        r = evaluate_investment([-100, 0, 0], 5)
        self.assertEqual(r.irr_status, "no_positive_inflows")
        self.assertIsNone(r.discounted_payback_periods)

    def test_recovery_at_exact_break_even_and_one_cent_short(self):
        for rate in range(1, 101):
            with self.subTest(rate=rate):
                result = evaluate_investment([-100, 100 + rate], rate)
                self.assertEqual(result.net_present_value, 0)
                self.assertEqual(result.discounted_payback_periods, 1)
                self.assertEqual(result.sustained_discounted_payback_periods, 1)
        short = evaluate_investment([-10**12, "999999999999.99"], 0)
        self.assertEqual(short.final_cash_flow, D("-0.01"))
        self.assertIsNone(short.simple_payback_periods)
        self.assertIsNone(short.discounted_payback_periods)

    def test_recovery_reversals_and_peak_funding(self):
        result = evaluate_investment([-100, 120, -180, 200], 0)
        self.assertClose(result.simple_payback_periods, 100/120)
        self.assertEqual(result.sustained_simple_payback_periods, D("2.8"))
        self.assertEqual(result.sustained_discounted_payback_periods, D("2.8"))
        self.assertEqual((result.peak_cash_deficit, result.peak_cash_deficit_period), (160, 2))
        self.assertIn("2,80 períodos", investment_report_html(result))
        reversed_result = evaluate_investment([-100, 110, -1], 10)
        self.assertEqual(reversed_result.discounted_payback_periods, 1)
        self.assertIsNone(reversed_result.sustained_discounted_payback_periods)
        self.assertEqual(reversed_result.sustained_simple_payback_periods,
                         reversed_result.simple_payback_periods)
        self.assertEqual(evaluate_investment([-10, 10, -10], 0).peak_cash_deficit_period, 0)
        self.assertIsNone(evaluate_investment([0, 1, 0], 0).peak_cash_deficit_period)

    def test_peak_deficit_agrees_with_monthly_liquidity(self):
        flows = [-100, 120, -180, 200] + [0] * 9
        months = [agrofinbr.CashMonth(max(v, 0), max(-v, 0)) for v in flows[1:]]
        liquidity = agrofinbr.cash_liquidity(months)
        result = evaluate_investment(flows, 2)
        self.assertEqual(result.peak_cash_deficit, -flows[0] + liquidity.required_opening_cash)
        self.assertEqual(result.peak_cash_deficit_period, liquidity.minimum_cash_month)
        self.assertEqual(result.final_cash_flow, flows[0] + liquidity.closing_cash)

    def test_irr_cannot_round_to_invalid_discount_factor(self):
        result = evaluate_investment([-100, "1e-60"], 0)
        self.assertEqual(result.irr_status, "outside_numeric_range")
        self.assertIsNone(result.internal_rate_of_return_pct)

    def test_invalid_inputs(self):
        for flows, rate in (([], 10), ([-10], 0), ([-10, "NaN"], 0),
                            ([-10, 15], -100), ([-10, 15], "Infinity"),
                            ([-10]+[1]*601, 0), ("-1,2", 0)):
            with self.subTest(flows=flows, rate=rate), self.assertRaises(ValueError):
                evaluate_investment(flows, rate)

    def test_compare_same_horizon(self):
        results = compare_investments({"A": [-100, 60, 60], "B": [-100, 40, 90]}, 10)
        self.assertGreater(results["B"].net_present_value, results["A"].net_present_value)
        with self.assertRaises(ValueError):
            compare_investments({"A": [-100, 60], "B": [-100, 40, 90]}, 10)

    def test_price_schedule(self):
        r = financing_schedule(10000, 1, 12, "PRICE")
        self.assertEqual(len(r.installments), 12)
        self.assertEqual(r.installments[0].opening_balance, 10000)
        self.assertEqual(r.installments[-1].closing_balance, 0)
        for row in r.installments:
            self.assertClose(row.payment, loan_payment(10000, 1, 12))
        self.assertClose(sum(x.amortization for x in r.installments), 10000)
        self.assertClose(sum(x.payment for x in r.installments), r.total_paid)
        self.assertClose(r.total_interest, r.total_paid - 10000)

    def test_sac_and_price_difference(self):
        sac = financing_schedule(12000, 1, 12, "SAC")
        price = financing_schedule(12000, 1, 12, "PRICE")
        self.assertEqual(sac.installments[0].payment, 1120)
        self.assertEqual(sac.installments[-1].payment, 1010)
        self.assertEqual(sac.total_interest, 780)
        self.assertLess(sac.total_paid, price.total_paid)
        self.assertTrue(all(x.amortization == 1000 for x in sac.installments))

    def test_zero_rate_both_methods(self):
        for method in ("PRICE", "SAC"):
            r = financing_schedule(12000, 0, 12, method)
            self.assertEqual(r.total_paid, 12000)
            self.assertEqual(r.total_interest, 0)
            self.assertTrue(all(x.payment == 1000 for x in r.installments))

    def test_long_high_rate_price_stays_level(self):
        r = financing_schedule(10000, 50, 600)
        self.assertEqual(r.installments[-1].closing_balance, 0)
        self.assertGreater(r.installments[0].amortization, 0)
        self.assertClose(r.installments[0].payment, r.installments[-1].payment)

    def test_bad_financing(self):
        for args in ((0, 1, 12, "PRICE"), (100, -1, 12, "SAC"),
                     (100, 101, 12, "PRICE"), (100, 1, True, "PRICE"),
                     (100, 1, 601, "SAC"), (100, 1, 12, "OTHER")):
            with self.subTest(args=args), self.assertRaises(ValueError):
                financing_schedule(*args)

    def test_cli(self):
        with redirect_stdout(StringIO()) as out:
            self.assertEqual(main(["investment", "10", "-1000", "550", "605"]), 0)
        r = json.loads(out.getvalue())
        self.assertClose(D(r["net_present_value"]), 0)
        with redirect_stdout(StringIO()) as out:
            self.assertEqual(main(["financing", "12000", "1", "12", "--method", "SAC"]), 0)
        self.assertEqual(D(json.loads(out.getvalue())["total_interest"]), 780)

    def test_export_numeric_csv(self):
        report = evaluate_investment([-1000, 550, 605], 10)
        flows = list(csv.DictReader(StringIO(investment_csv(report))))
        self.assertEqual(len(flows), 3)
        self.assertEqual(flows[0]["cash_flow_brl"], "-1000")
        self.assertClose(D(flows[2]["discounted_cash_flow_brl"]), 500)
        loan = financing_schedule(12000, 1, 12, "SAC")
        rows = list(csv.DictReader(StringIO(financing_csv(loan))))
        self.assertEqual(len(rows), 12)
        self.assertEqual(D(rows[0]["payment_brl"]), 1120)
        self.assertEqual(D(rows[-1]["closing_balance_brl"]), 0)
        with redirect_stdout(StringIO()) as out:
            self.assertEqual(main(["investment", "10", "-1000", "550", "605", "--csv"]), 0)
        self.assertEqual(out.getvalue(), investment_csv(report))
        with redirect_stdout(StringIO()) as out:
            self.assertEqual(main(["financing", "12000", "1", "12", "--method", "SAC", "--csv"]), 0)
        self.assertEqual(out.getvalue(), financing_csv(loan))

    def test_investment_report_html_and_validation(self):
        ok_res = evaluate_investment([-1000, 550, 605], 10)
        html = investment_report_html(ok_res)
        self.assertIn("default-src 'none'; style-src 'unsafe-inline'; object-src 'none'; base-uri 'none'; form-action 'none'", html)
        self.assertIn('id="chart-key"', html)
        self.assertIn('id="chart-scale"', html)
        self.assertIn('id="investment-chart"', html)
        self.assertIn("10,00%", html)
        self.assertIn("R$ 155,00", html)

        nonconv = evaluate_investment([-100, 230, -132], 10)
        nc_html = investment_report_html(nonconv)
        self.assertIn("Não aplicável (Fluxos não convencionais)", nc_html)
        self.assertIn("-R$ 2,00", nc_html)

        zero_res = evaluate_investment([0, 0], 0)
        zero_html = investment_report_html(zero_res, title='Inv <script>alert(1)</script>')
        self.assertIn("Todos os resultados são R$ 0,00.", zero_html)
        self.assertIn("Sem desembolso inicial", zero_html)
        self.assertNotIn("Não recupera", zero_html)
        self.assertIn("Não recupera", investment_report_html(evaluate_investment([-100, 99], 0)))
        self.assertIn("&lt;script&gt;alert(1)&lt;/script&gt;", zero_html)
        self.assertNotIn("<script>", zero_html)

        with self.assertRaises(ValueError):
            investment_report_html("not-an-investment")
        for bad_title in ("", "  ", "bad\ntitle", "x" * 141, 123):
            with self.subTest(bad_title=bad_title), self.assertRaises(ValueError):
                investment_report_html(ok_res, title=bad_title)

    def test_financing_report_html_and_validation(self):
        sac = financing_schedule(12000, 1, 12, "SAC")
        sac_html = financing_report_html(sac)
        self.assertIn("default-src 'none'; style-src 'unsafe-inline'; object-src 'none'; base-uri 'none'; form-action 'none'", sac_html)
        self.assertIn('id="chart-key"', sac_html)
        self.assertIn('id="chart-scale"', sac_html)
        self.assertIn('id="financing-chart"', sac_html)
        self.assertIn("SAC", sac_html)
        self.assertIn("R$ 12.000,00", sac_html)
        self.assertIn("R$ 780,00", sac_html)

        zero_rate = financing_schedule(12000, 0, 12, "PRICE")
        zr_html = financing_report_html(zero_rate, title='Fin <script>alert(1)</script>')
        self.assertIn("PRICE", zr_html)
        self.assertIn("R$ 0,00", zr_html)
        self.assertIn("&lt;script&gt;alert(1)&lt;/script&gt;", zr_html)
        self.assertNotIn("<script>", zr_html)

        with self.assertRaises(ValueError):
            financing_report_html("not-a-financing")
        for bad_title in ("", "  ", "bad\ntitle", "x" * 141, 123):
            with self.subTest(bad_title=bad_title), self.assertRaises(ValueError):
                financing_report_html(sac, title=bad_title)

    def test_investment_and_financing_cli_html_and_errors(self):
        env = {**os.environ, "PYTHONUTF8": "0"}
        env.setdefault("PYTHONPATH", str(Path(agrofinbr.__file__).resolve().parents[1]))
        env.pop("PYTHONIOENCODING", None)

        inv_proc = subprocess.run(
            [sys.executable, "-m", "agrofinbr", "investment", "--html", "--title", "Armazém Grãos 2026", "10", "--", "-1000", "550", "605"],
            env=env, capture_output=True, timeout=15,
        )
        self.assertEqual(inv_proc.returncode, 0, inv_proc.stderr.decode("utf-8", "replace"))
        inv_out = inv_proc.stdout.decode("utf-8")
        self.assertIn("Armazém Grãos 2026", inv_out)
        self.assertIn("R$ 155,00", inv_out)

        inv_title_err = subprocess.run(
            [sys.executable, "-m", "agrofinbr", "investment", "--title", "Sem HTML", "10", "--", "-1000", "550", "605"],
            env=env, capture_output=True, timeout=15,
        )
        self.assertNotEqual(inv_title_err.returncode, 0)
        self.assertIn("--title requires --html", inv_title_err.stderr.decode("utf-8", "replace"))

        inv_mutex_err = subprocess.run(
            [sys.executable, "-m", "agrofinbr", "investment", "--csv", "--html", "10", "--", "-1000", "550", "605"],
            env=env, capture_output=True, timeout=15,
        )
        self.assertNotEqual(inv_mutex_err.returncode, 0)

        fin_proc = subprocess.run(
            [sys.executable, "-m", "agrofinbr", "financing", "12000", "1", "12", "--method", "SAC", "--html", "--title", "Custeio Máquinas 2026"],
            env=env, capture_output=True, timeout=15,
        )
        self.assertEqual(fin_proc.returncode, 0, fin_proc.stderr.decode("utf-8", "replace"))
        fin_out = fin_proc.stdout.decode("utf-8")
        self.assertIn("Custeio Máquinas 2026", fin_out)
        self.assertIn("R$ 780,00", fin_out)

        fin_title_err = subprocess.run(
            [sys.executable, "-m", "agrofinbr", "financing", "12000", "1", "12", "--title", "Sem HTML"],
            env=env, capture_output=True, timeout=15,
        )
        self.assertNotEqual(fin_title_err.returncode, 0)
        self.assertIn("--title requires --html", fin_title_err.stderr.decode("utf-8", "replace"))

        fin_mutex_err = subprocess.run(
            [sys.executable, "-m", "agrofinbr", "financing", "12000", "1", "12", "--csv", "--html"],
            env=env, capture_output=True, timeout=15,
        )
        self.assertNotEqual(fin_mutex_err.returncode, 0)
