"""Synthetic independent regression cases for extreme Decimal inputs."""
import unittest
from decimal import Decimal as D, localcontext
from fractions import Fraction
from random import Random

from agrofinbr import compound_return, evaluate_investment, loan_payment


class NumericBoundaryTests(unittest.TestCase):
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
