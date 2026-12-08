import unittest
from decimal import Decimal as D
from agrofinbr import hedge_scenario


def run(side="sell", **kw):
    args=dict(contract="BGI",side=side,expected=2000,conservative=1800,actual=1800,
              cover_pct=100,other_net=-450000,future_entry=300,future_exit=250,basis=-10,
              strike=290,premium=8,futures_fee=20,option_fee=20,collateral=3000,
              adverse_move=40,cash_available=50000,target=0)
    args.update(kw)
    return hedge_scenario(**args)


class HedgeTests(unittest.TestCase):
    def test_seller_manual(self):
        r=run()
        self.assertEqual(r.contracts,5)
        self.assertEqual(r.protected_units,1650)
        self.assertEqual(r.unhedged_result,-18000)
        self.assertEqual(r.futures_result,64400)
        self.assertEqual(r.option_result,34700)
        self.assertEqual(r.option_premium_total,13200)
        self.assertEqual(r.futures_cash_stress,81100)
        self.assertEqual(r.futures_cash_shortfall,31100)
        self.assertEqual(r.option_cash_outlay,13300)
        self.assertEqual(r.excess_units,0)
        self.assertAlmostEqual(float(r.max_option_premium_for_target),47900/1650)
        self.assertAlmostEqual(float(r.max_option_premium_vs_unhedged),65900/1650)

    def test_buyer_manual(self):
        r=run("buy",contract="CCM",expected=1000,conservative=900,actual=900,
              other_net=100000,future_entry=65,future_exit=90,basis=5,strike=70,premium=3)
        self.assertEqual(r.contracts,2)
        self.assertEqual(r.unhedged_result,14500)
        self.assertEqual(r.futures_result,36960)
        self.assertEqual(r.option_result,29760)
        self.assertAlmostEqual(float(r.futures_effective_price),95-22460/900)

    def test_rounding_and_overhedge(self):
        r=run(actual=1000)
        self.assertEqual(r.excess_units,650)
        r=run(conservative=100)
        self.assertEqual(r.contracts,0)
        self.assertEqual(r.futures_result,r.unhedged_result)
        self.assertIsNone(r.max_option_premium_for_target)
        r=run(actual=0)
        self.assertIsNone(r.coverage_actual_pct)
        self.assertIsNone(r.futures_effective_price)
        self.assertEqual(r.excess_units,1650)

    def test_rising_and_basis(self):
        r=run(future_exit=350)
        self.assertEqual(r.option_gross_payoff,0)
        self.assertEqual(r.option_result,r.unhedged_result-13300)
        self.assertIsNone(r.max_option_premium_vs_unhedged)
        self.assertEqual(run(basis=-20).futures_result,run().futures_result-18000)

    def test_invalid(self):
        for kw in (dict(expected=0),dict(conservative=2001),dict(cover_pct=101),
                   dict(basis=-251),dict(premium=True),dict(contract="SOY"),
                   dict(premium="0.001"),dict(cash_available=-1)):
            with self.subTest(kw=kw),self.assertRaises(ValueError):
                run(**kw)
