"""Synthetic independent regression cases for extreme Decimal inputs."""
import unittest
from decimal import Decimal as D, localcontext
from fractions import Fraction
from random import Random

from agrofinbr import compound_return, evaluate_investment, hedge_scenario, loan_payment
from agrofinbr.regional import _display as _regional_display
from agrofinbr.reporting import _money as _report_money
from agrofinbr.study import _decimal as _study_decimal
from agrofinbr.wholefarm import _money as _wholefarm_money


class NumericBoundaryTests(unittest.TestCase):
    def test_report_brl_matches_half_cent_display_in_browser(self):
        from decimal import ROUND_DOWN, ROUND_UP
        from agrofinbr import FeedIngredient, feed_budget, feed_budget_report_html

        for rounding in (ROUND_DOWN, ROUND_UP):
            with self.subTest(rounding=rounding), localcontext() as ctx:
                ctx.prec = 3
                ctx.rounding = rounding
                self.assertEqual(_report_money(D("-12345.005")), "-R$ 12.345,01")
                self.assertEqual(_report_money(D("-0.0049")), "R$ 0,00")
                budget = feed_budget([FeedIngredient(1, 50, 0, D("1.005"))], 1)
                self.assertEqual(budget.total_feed_cost, D("1.005"))
                report = feed_budget_report_html(budget)
                self.assertIn("R$ 1,01", report)
                self.assertNotIn("R$ 1,00", report)
                self.assertEqual(ctx.rounding, rounding)

    def test_planning_report_preserves_sides_of_rational_half_cent(self):
        from agrofinbr.reporting import _signed_bar_rows_and_scale

        tie = Fraction(201, 200)
        epsilon = Fraction(1, 10**48)
        for value, expected in [(tie - epsilon, "1,00"), (tie, "1,01"), (tie + epsilon, "1,01")]:
            with self.subTest(value=value):
                self.assertEqual(_report_money(-value), "-R$ " + expected)
                scale, rows = _signed_bar_rows_and_scale([("Atividade", value)])
                self.assertIn(" a R$ " + expected, scale)
                self.assertIn("R$ " + expected + "</span>", rows[0])

    def test_zero_rate_loan_context_invariance(self):
        exact = Fraction(1000, 3)
        with localcontext() as ctx:
            ctx.prec = 40
            expected = D(exact.numerator) / D(exact.denominator)
        for precision in (7, 28, 80):
            with self.subTest(precision=precision), localcontext() as ctx:
                ctx.prec = precision
                self.assertEqual(loan_payment(1000, 0, 3), expected)

    def test_total_loss_absorbing_even_after_large_gain(self):
        for rates in ([-100, "1e45"], ["1e45", -100], [5, -100, 8, "1e45"]):
            with self.subTest(rates=rates):
                factor = Fraction(1)
                for r in rates:
                    factor *= 1 + Fraction(D(str(r))) / 100
                self.assertEqual(factor, 0)
                self.assertEqual(compound_return(rates), -100)

    def test_total_loss_does_not_skip_invalid_rates(self):
        for invalid in (-101, "NaN", "Infinity"):
            with self.subTest(invalid=invalid), self.assertRaises(ValueError):
                compound_return([-100, invalid])

    def test_compound_against_exact_rational_oracle(self):
        rng = Random(20261210)
        for _ in range(250):
            rates = [D(rng.randint(-10000, 30000)).scaleb(-2) for _ in range(5)]
            factor = Fraction(1)
            for r in rates:
                factor *= 1 + Fraction(r) / 100
            exact = (factor - 1) * 100
            with localcontext() as ctx:
                ctx.prec = 40
                expected = D(exact.numerator) / D(exact.denominator)
            self.assertEqual(compound_return(rates), expected)

    def test_npv_discount_just_above_minus_100(self):
        rate = D("-99." + "9" * 42)
        exact = Fraction(100) / (1 + Fraction(rate) / 100)
        with localcontext() as ctx:
            ctx.prec = 40
            discounted = D(exact.numerator) / D(exact.denominator)
            expected = discounted - 100
        result = evaluate_investment([-100, 100], rate)
        self.assertEqual(result.rows[1].discounted_cash_flow, discounted)
        self.assertEqual(result.net_present_value, expected)
        self.assertEqual(result.internal_rate_of_return_pct, 0)

    def test_cash_flow_limit_is_exact_under_low_precision(self):
        too_large = D("1000000000000000000000000.01")
        for amount in (too_large, too_large.copy_negate()):
            with self.subTest(amount=amount), localcontext() as ctx:
                ctx.prec = 7
                with self.assertRaises(ValueError):
                    evaluate_investment([amount, 0], 0)
                self.assertEqual(evaluate_investment([D("1e24"), 0], 0).net_present_value, D("1e24"))

    def test_copy_abs_context_invariance_n05_to_n09(self):
        with localcontext() as ctx:
            ctx.prec = 7
            # N05: hedge._decimal uses copy_abs() against 1e9 limit
            for bad_other in ("1000000000.01", "-1000000000.01"):
                with self.assertRaises(ValueError):
                    hedge_scenario("BGI", "sell", 330, 330, 330, 100, bad_other, 300, 300, 0, 300, 0, 0, 0, 0, 0, 0)
            self.assertEqual(
                hedge_scenario("BGI", "sell", 330, 330, 330, 100, "-1000000000", 300, 300, 0, 300, 0, 0, 0, 0, 0, 0).contracts,
                1,
            )
            # N06: wholefarm._money uses copy_abs() against 1e15 limit
            too_big_wf = D("1000000000000000.01")
            for amt in (too_big_wf, too_big_wf.copy_negate()):
                with self.assertRaises(ValueError):
                    _wholefarm_money(amt, signed=True)
            # N07: study._decimal uses copy_abs() against 1e16 limit
            with self.assertRaises(ValueError):
                _study_decimal("10000000000000000.01")
            # N08: regional._display uses copy_abs() above 1e30 threshold
            huge = D("1000000000000000000000000000001")
            self.assertEqual(_regional_display(huge), "1.0000E+30")
            self.assertEqual(_regional_display(huge.copy_negate()), "-1.0000E+30")

        with localcontext() as ctx:
            # N09: reporting._money uses copy_abs() so low caller precision never corrupts formatting
            ctx.prec = 3
            self.assertEqual(_report_money(D("12345.67")), "R$ 12.345,67")
            self.assertEqual(_report_money(D("-12345.67")), "-R$ 12.345,67")
