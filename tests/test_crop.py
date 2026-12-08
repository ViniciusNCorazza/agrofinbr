import json
import unittest
from decimal import Decimal as D
from io import StringIO
from contextlib import redirect_stdout
from agrofinbr import crop_season, economic_budget
from agrofinbr.cli import main


class CropSeasonTests(unittest.TestCase):
    def test_reference(self):
        r=crop_season(100,60,150,5000,cot_additions_per_ha=500,
                      ct_additions_per_ha=1000)
        self.assertEqual(r.base.expected_sales_units,6000)
        self.assertEqual(r.base.total_revenue,900000)
        self.assertEqual([x.cost_per_ha for x in r.base.layers],[5000,5500,6500])
        self.assertEqual([x.margin_total for x in r.base.layers],[400000,350000,250000])
        self.assertAlmostEqual(r.base.layers[2].cost_per_sold_unit,D(6500)/60)
        self.assertAlmostEqual(r.base.layers[2].break_even_yield,D(6500)/150)
        self.assertEqual(r.stress.sold_yield_per_ha,48)
        self.assertEqual(r.stress.unit_price,135)
        self.assertEqual(r.stress.layers[2].cost_per_ha,7000)
        self.assertEqual(r.stress.layers[2].margin_total,-52000)
        self.assertEqual(r.change_in_economic_result,-302000)
        self.assertEqual(r.base.coverage,"covers_ct")
        self.assertEqual(r.stress.coverage,"covers_cot_only")

    def test_costs_do_not_disappear_with_crop_failure(self):
        r=crop_season(10,60,150,5000,cot_additions_per_ha=500,
                      ct_additions_per_ha=1000,yield_change_pct=-100,
                      price_change_pct=0,coe_change_pct=0)
        self.assertEqual(r.stress.total_revenue,0)
        self.assertEqual(r.stress.layers[-1].margin_total,-65000)
        self.assertIsNone(r.stress.layers[-1].cost_per_sold_unit)
        self.assertIsNone(r.stress.economic_margin_pct)

    def test_zero_price(self):
        r=crop_season(1,10,0,1)
        self.assertIsNone(r.base.layers[-1].break_even_yield)
        self.assertEqual(r.base.layers[-1].cost_per_sold_unit,D(".1"))
        self.assertEqual(r.base.coverage,"below_coe")

    def test_coverage_and_equalities(self):
        for revenue,state in [(4,"below_coe"),(5,"covers_coe_only"),(6,"covers_cot_only"),(7,"covers_ct")]:
            r=crop_season(1,1,revenue,5,cot_additions_per_ha=1,ct_additions_per_ha=1)
            self.assertEqual(r.base.coverage,state)
        self.assertEqual(crop_season(1,0,0,0).base.coverage,"covers_ct")

    def test_reconciles_with_economic_budget(self):
        a=crop_season("1.5","2.25","3.5","4.75",cot_additions_per_ha="0.25",ct_additions_per_ha="1.25").base
        b=economic_budget(a.total_revenue,D("4.75")*D("1.5"),
                          depreciation=D(".25")*D("1.5"),
                          land_opportunity=D("1.25")*D("1.5"),quantity=a.expected_sales_units)
        self.assertEqual(a.layers[-1].margin_total,b.economic_profit)
        self.assertEqual(a.layers[-1].total_cost,b.ct)
        self.assertAlmostEqual(a.layers[-1].cost_per_sold_unit,b.ct_per_unit)

    def test_validation(self):
        for args in [(0,1,1,1),(1,-1,1,1),(1,1,True,1),(1,1,1,"NaN"),(1,1,1,"1e10")]:
            with self.assertRaises(ValueError): crop_season(*args)
        for shock in (-101,1001,"NaN",True):
            with self.assertRaises(ValueError): crop_season(1,1,1,1,coe_change_pct=shock)

    def test_cli(self):
        with redirect_stdout(StringIO()) as out:
            self.assertEqual(main(["crop-season","100","60","150","5000",
                                   "--cot-additions-per-ha","500","--ct-additions-per-ha","1000"]),0)
        r=json.loads(out.getvalue())
        self.assertEqual(D(r["stress"]["layers"][-1]["margin_total"]),-52000)
