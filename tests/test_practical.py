import unittest
from decimal import Decimal as D
from agrofinbr import feedlot_budget, finishing_gain, dairy_cost_detail, contractor_hour_equivalent


class PracticalTests(unittest.TestCase):
    def report(self, gain=1.5, sold=99):
        return feedlot_budget(heads_placed=100,heads_sold=sold,days=100,
                              initial_weight_kg=360,daily_gain_kg=gain,carcass_yield_pct=55,
                              purchase_price_per_head=3000,feed_cost_per_head_day=12,
                              other_cost_per_head_day=2,other_lot_cost=10000,
                              sale_price_per_arroba=280,animal_days=9950)

    def test_gain_denominators(self):
        r=finishing_gain(self.report(),50)
        self.assertEqual(r.nonpurchase_cost,149300)
        self.assertEqual(r.live_gain_kg_sold_heads,14850)
        self.assertEqual(r.estimated_carcass_gain_arrobas,D("663.3"))
        self.assertAlmostEqual(r.cost_per_estimated_gain_arroba,D(149300)/D("663.3"))
        self.assertAlmostEqual(r.cost_per_live_gain_kg,D(149300)/14850)
        self.assertIsNone(finishing_gain(self.report()).estimated_carcass_gain_arrobas)

    def test_gain_undefined(self):
        self.assertIsNone(finishing_gain(self.report(0),55).cost_per_live_gain_kg)
        self.assertIsNone(finishing_gain(self.report(0),55).cost_per_estimated_gain_arroba)
        self.assertIsNone(finishing_gain(self.report(sold=0),50).cost_per_estimated_gain_arroba)
        with self.assertRaises(ValueError): finishing_gain(self.report(),0)

    def test_dairy_detail(self):
        r=dairy_cost_detail(days=30,average_lactating_cows=50,liters_produced=30000,
                            liters_sold=29000,milk_price_per_liter=2.5,feed=30000,
                            paid_labor=6000,animal_health=2000,reproduction=1000,
                            energy_fuel=2000,other_operating=4000,depreciation=7000,
                            unpaid_management=5000,own_resources_opportunity=4000,
                            other_revenue=2000)
        self.assertEqual(r.liters_per_cow_day,20)
        self.assertEqual(r.economics.coe,45000)
        self.assertEqual(r.economics.cot,57000)
        self.assertEqual(r.economics.ct,61000)
        self.assertEqual(r.economics.economic_profit,13500)
        self.assertAlmostEqual(r.total_cost_per_produced_liter,D(61000)/30000)
        self.assertAlmostEqual(r.total_cost_per_sold_liter,D(61000)/29000)
        self.assertAlmostEqual(r.ct_break_even_price,D(59000)/29000)
        self.assertEqual(sum(v for _,v in r.operating_costs),45000)

    def test_zero_milk_and_other_revenue(self):
        args=dict(days=30,average_lactating_cows=0,liters_produced=0,liters_sold=0,
                  milk_price_per_liter=2,feed=100,other_revenue=200)
        r=dairy_cost_detail(**args)
        self.assertEqual(r.economics.economic_profit,100)
        self.assertIsNone(r.ct_break_even_price)
        args.update(average_lactating_cows=1,liters_produced=10,liters_sold=10)
        self.assertEqual(dairy_cost_detail(**args).ct_break_even_price,0)
        with self.assertRaises(ValueError): dairy_cost_detail(**{**args,"liters_sold":11})

    def test_quote_conversion(self):
        self.assertEqual(contractor_hour_equivalent(140,"1.8"),252)
        with self.assertRaises(ValueError): contractor_hour_equivalent(100,0)
