import unittest
from decimal import Decimal as D, localcontext
from fractions import Fraction
from random import Random
from agrofinbr import farm_budget, loan_payment, productivity, real_return, compound_return

class FinanceTests(unittest.TestCase):
    def test_budget(self):
        b = farm_budget(1000, 120, 75, 20000)
        self.assertEqual((b.revenue, b.total_cost, b.operating_result), (D(120000), D(95000), D(25000)))
        self.assertEqual(b.break_even_price, D(95))
        self.assertAlmostEqual(float(b.break_even_quantity), 444.444444, places=5)
        self.assertAlmostEqual(float(b.margin_pct), 20.833333, places=5)

    def test_zero_budget(self):
        b = farm_budget(0, 10, 10, 100)
        self.assertEqual(b.operating_result, -100)
        self.assertIsNone(b.margin_pct)
        self.assertIsNone(b.break_even_price)
        self.assertIsNone(b.break_even_quantity)

    def test_invalid_budget(self):
        for x in (-1, 'NaN', 'Infinity'):
            with self.subTest(x=x), self.assertRaises(ValueError):
                farm_budget(x, 10, 5, 100)

    def test_loan_zero(self):
        self.assertEqual(loan_payment(12000, 0, 12), D(1000))

    def test_loan_price(self):
        self.assertEqual(loan_payment(10000, 1, 12).quantize(D('.01')), D('888.49'))

    def test_loan_invalid(self):
        for months in (0, -1, 1.2, True):
            with self.subTest(months=months), self.assertRaises(ValueError):
                loan_payment(1000, 1, months)

    def test_real_return(self):
        self.assertAlmostEqual(float(real_return(10, 5)), 4.76190476, places=7)
        self.assertEqual(real_return(5, 5), 0)
        with self.assertRaises(ValueError):
            real_return(10, -100)

    def test_real_return_exact_fraction_oracle_and_tiny_rates(self):
        # Independent exact rational growth factors; no call to the
        # implementation formula. Include cases previously rounded to zero.
        rng = Random(9018)
        pairs = [(D("1e-30"), D(0)), (D("1.000000000000000000000000000001"), D(1)),
                 (D(-100), D("-99.999999999999999999999999999999")),
                 (D(0), D("-99.999999999999999999999999999999"))]
        pairs.extend((D(rng.randrange(-10000, 100001))/100,
                      D(rng.randrange(-9999, 100001))/100) for _ in range(500))
        for nominal, inflation in pairs:
            exact = ((1 + Fraction(nominal)/100) /
                     (1 + Fraction(inflation)/100) - 1) * 100
            with localcontext() as ctx:
                ctx.prec = 7
                actual = real_return(nominal, inflation)
            with localcontext() as ctx:
                ctx.prec = 80
                expected = D(exact.numerator) / D(exact.denominator)
                if not expected:
                    self.assertEqual(actual, 0)
                else:
                    self.assertLessEqual(abs((actual-expected)/expected), D("1e-38"))
        self.assertEqual(real_return("1e-30", 0), D("1e-30"))

    def test_price_payment_independent_present_value(self):
        # Independent sum of discounted level cash flows, not the annuity
        # closed form in loan_payment. Reproducible synthetic cases.
        rng = Random(317)
        with localcontext() as ctx:
            ctx.prec = 80
            for _ in range(120):
                principal = D(rng.randrange(1, 100000001))/100
                rate = D(rng.randrange(0, 5001))/100
                months = rng.randint(1, 120)
                factor = 1 + rate/100
                discount_sum = sum((factor**(-i) for i in range(1, months+1)), D(0))
                payment = loan_payment(principal, rate, months)
                self.assertLessEqual(abs(payment*discount_sum-principal)/principal, D("1e-26"))

    def test_compound(self):
        self.assertEqual(compound_return([1, 2, -1]), D('1.9898'))
        self.assertEqual(compound_return([]), 0)
        with self.assertRaises(ValueError):
            compound_return([-101])

    def test_productivity(self):
        self.assertEqual(productivity(60000, 10), 6000)
        with self.assertRaises(ValueError):
            productivity(1, 0)
