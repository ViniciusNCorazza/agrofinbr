import json
import unittest
from decimal import Decimal as D
from io import StringIO
from contextlib import redirect_stdout
from agrofinbr import compare_machinery, field_capacity
from agrofinbr.cli import main


class MachineryTests(unittest.TestCase):
    def test_metric_field_capacity(self):
        r=field_capacity(4,6,75,180)
        self.assertEqual(r.theoretical_ha_per_hour,D("2.4"))
        self.assertEqual(r.effective_ha_per_hour,D("1.8"))
        self.assertEqual(r.required_hours,100)

    def test_reference_costs_and_break_even(self):
        args=dict(annual_other_fixed_costs=10000,fuel_litres_per_hour=15,
                  fuel_price_per_litre=6,repairs_per_hour=25,lubricants_per_hour=5,
                  labor_per_hour=30,custom_cost_per_hour=250,custom_fixed_cost=2000,
                  maximum_own_hours=700)
        r=compare_machinery(300000,60000,10,8,500,**args)
        self.assertEqual(r.annual_depreciation,24000)
        self.assertEqual(r.average_machine_capital,180000)
        self.assertEqual(r.annual_capital_cost,14400)
        self.assertEqual(r.ownership_fixed_cost,48400)
        self.assertEqual(r.ownership_variable_per_hour,150)
        self.assertEqual(r.ownership_annual_cost,123400)
        self.assertEqual(r.custom_annual_cost,127000)
        self.assertEqual(r.difference_owned_minus_custom,-3600)
        self.assertEqual(r.equal_cost_hours,464)
        self.assertTrue(r.ownership_feasible_by_hours)
        equal=compare_machinery(300000,60000,10,8,464,**args)
        self.assertEqual(equal.difference_owned_minus_custom,0)
        overloaded=compare_machinery(300000,60000,10,8,800,**args)
        self.assertFalse(overloaded.ownership_feasible_by_hours)

    def test_zero_hours_and_equal_curves(self):
        r=compare_machinery(0,0,1,0,0,labor_per_hour=100,custom_cost_per_hour=100)
        self.assertTrue(r.identical_cost_curves)
        self.assertIsNone(r.equal_cost_hours)
        self.assertIsNone(r.ownership_cost_per_hour)
        self.assertIsNone(r.ownership_feasible_by_hours)
        r=compare_machinery(0,0,1,0,0,annual_other_fixed_costs=10,
                            labor_per_hour=100,custom_cost_per_hour=100)
        self.assertFalse(r.identical_cost_curves)
        self.assertIsNone(r.equal_cost_hours)

    def test_negative_crossing_and_reverse_crossing(self):
        r=compare_machinery(0,0,1,0,1,annual_other_fixed_costs=100,
                            labor_per_hour=20,custom_cost_per_hour=10)
        self.assertIsNone(r.equal_cost_hours)
        r=compare_machinery(0,0,1,0,5,labor_per_hour=20,
                            custom_cost_per_hour=10,custom_fixed_cost=100)
        self.assertEqual(r.equal_cost_hours,10)
        self.assertEqual(r.difference_owned_minus_custom,-50)

    def test_invalid_inputs(self):
        for values in ((0,5,80,10),(4,0,80,10),(4,5,0,10),(4,5,101,10),(4,5,80,-1)):
            with self.assertRaises(ValueError): field_capacity(*values)
        for values in ((100,101,10,8,500),(100,0,0,8,500),(100,0,101,8,500),(100,0,10,1001,500),(100,0,10,8,-1)):
            with self.assertRaises(ValueError): compare_machinery(*values,custom_cost_per_hour=10)

    def test_cli(self):
        with redirect_stdout(StringIO()) as out:
            self.assertEqual(main(["field-capacity","4","6","75","180"]),0)
        self.assertEqual(D(json.loads(out.getvalue())["required_hours"]),100)
        with redirect_stdout(StringIO()) as out:
            self.assertEqual(main(["machinery","300000","60000","10","8","500",
                                   "--annual-other-fixed-costs","10000","--fuel-litres-per-hour","15",
                                   "--fuel-price-per-litre","6","--repairs-per-hour","25",
                                   "--lubricants-per-hour","5","--labor-per-hour","30",
                                   "--custom-cost-per-hour","250","--custom-fixed-cost","2000"]),0)
        self.assertEqual(D(json.loads(out.getvalue())["equal_cost_hours"]),464)

    def test_small_valid_capital_intermediate(self):
        r=compare_machinery("1e-12",0,1,100,1,custom_cost_per_hour=1)
        self.assertEqual(r.annual_capital_cost,D("5e-13"))
