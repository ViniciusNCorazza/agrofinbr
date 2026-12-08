import csv
import json
import unittest
from contextlib import redirect_stdout
from decimal import Decimal as D
from io import StringIO

from agrofinbr import evaluate_investment, compare_investments, financing_schedule, loan_payment, investment_csv, financing_csv
from agrofinbr.cli import main


class InvestmentTests(unittest.TestCase):
    def assertClose(self, actual, expected, places=8):
        self.assertAlmostEqual(float(actual), float(expected), places=places)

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
