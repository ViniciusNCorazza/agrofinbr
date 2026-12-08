import unittest
from decimal import Decimal as D
from io import StringIO
from contextlib import redirect_stdout
import json
from agrofinbr import LandPayment,compare_land_payments
from agrofinbr.cli import main


class LandTests(unittest.TestCase):
    def setUp(self):
        self.offers=[LandPayment("cash","cash",1800),LandPayment("units","product_units",12),
                     LandPayment("share","revenue_share",20)]

    def test_reference(self):
        r=compare_land_payments(100,60,150,6000,target_per_ha=500,offers=self.offers)
        self.assertEqual(r.revenue_per_ha,9000)
        self.assertEqual(r.available_for_land_per_ha,2500)
        self.assertEqual(r.max_payment_per_ha,2500)
        self.assertAlmostEqual(r.max_product_units_per_ha,D(50)/3)
        self.assertAlmostEqual(r.max_revenue_share_pct,D(250)/9)
        for o in r.offers:
            self.assertEqual(o.payment_per_ha,1800)
            self.assertEqual(o.total_tenant_result,120000)
            self.assertTrue(o.meets_target)
        self.assertEqual([o.break_even_yield for o in r.offers],[52,52,50])

    def test_price_and_yield_change(self):
        r=compare_land_payments(100,45,120,6000,offers=self.offers)
        self.assertIsNone(r.max_payment_per_ha)
        self.assertEqual(r.available_for_land_per_ha,-600)
        self.assertEqual([o.tenant_result_per_ha for o in r.offers],[-2400,-2040,-1680])
        self.assertTrue(all(not o.meets_target for o in r.offers))

    def test_zero_price_and_full_share(self):
        r=compare_land_payments(1,0,0,0,offers=[LandPayment("all","revenue_share",100)])
        self.assertEqual(r.max_payment_per_ha,0)
        self.assertIsNone(r.max_product_units_per_ha)
        self.assertIsNone(r.max_revenue_share_pct)
        self.assertIsNone(r.offers[0].break_even_yield)
        r=compare_land_payments(1,10,10,0,offers=[LandPayment("all","revenue_share",100)])
        self.assertEqual(r.max_revenue_share_pct,100)
        self.assertIsNone(r.offers[0].break_even_yield)

    def test_validation(self):
        for bad in (("a","bad",0),("a","revenue_share",101),("a","cash",-1),("a","cash",True)):
            with self.assertRaises(ValueError): LandPayment(*bad)
        with self.assertRaises(ValueError): compare_land_payments(0,60,150,6000)
        with self.assertRaises(ValueError): compare_land_payments(1,60,150,6000,offers=self.offers+self.offers)
        with self.assertRaises(ValueError): compare_land_payments(1,60,150,6000,offers=None)

    def test_cli(self):
        with redirect_stdout(StringIO()) as out:
            self.assertEqual(main(["land-payments","100","60","150","6000","--target-per-ha","500",
                                   "--offer","cash","cash","1800","--offer","units","product_units","12"]),0)
        self.assertEqual(D(json.loads(out.getvalue())["max_payment_per_ha"]),2500)
