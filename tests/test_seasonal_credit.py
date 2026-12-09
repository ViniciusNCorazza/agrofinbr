import unittest
from decimal import Decimal as D
from io import StringIO
from contextlib import redirect_stdout
import json
from agrofinbr import seasonal_credit, financing_schedule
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
