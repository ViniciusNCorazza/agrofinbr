import unittest
from decimal import Decimal as D
from agrofinbr import BalanceSheet, balance_position, financial_diagnosis


class DiagnosisTests(unittest.TestCase):
    def test_reference_and_accounting_identity(self):
        opening=BalanceSheet(200000,800000,100000,400000)
        closing=BalanceSheet(300000,900000,150000,350000)
        r=financial_diagnosis(opening,closing,gross_revenue=550000,
                              net_farm_income=100000,interest_expense=30000,
                              unpaid_labor_management=20000)
        self.assertEqual(r.closing.equity,700000)
        self.assertEqual(r.closing.working_capital,150000)
        self.assertEqual(r.closing.current_ratio,2)
        self.assertAlmostEqual(r.closing.debt_to_assets_pct+r.closing.equity_to_assets_pct,100)
        self.assertEqual(r.average_assets,1100000)
        self.assertEqual(r.average_equity,600000)
        self.assertEqual(r.return_to_assets,110000)
        self.assertEqual(r.return_to_equity,80000)
        self.assertEqual(r.return_on_assets_pct,10)
        self.assertAlmostEqual(r.return_on_equity_pct,D(40)/3)
        self.assertAlmostEqual(r.operating_profit_margin_pct*r.asset_turnover,10)
        self.assertAlmostEqual(r.working_capital_to_revenue_pct,D(1500)/55)

    def test_negative_equity_and_zero_denominators(self):
        s=BalanceSheet(0,0,10,20)
        r=financial_diagnosis(s,s,gross_revenue=0,net_farm_income=-50)
        self.assertEqual(r.closing.equity,-30)
        self.assertEqual(r.closing.working_capital,-10)
        self.assertEqual(r.closing.current_ratio,0)
        self.assertIsNone(r.closing.debt_to_assets_pct)
        self.assertIsNone(r.closing.debt_to_equity_pct)
        self.assertIsNone(r.return_on_assets_pct)
        self.assertIsNone(r.return_on_equity_pct)
        self.assertIsNone(r.net_farm_income_margin_pct)
        self.assertIsNone(r.working_capital_to_revenue_pct)

    def test_zero_liabilities_and_negative_income(self):
        s=BalanceSheet(50,50,0,0)
        r=financial_diagnosis(s,s,gross_revenue=100,net_farm_income=-10)
        self.assertIsNone(r.closing.current_ratio)
        self.assertEqual(r.closing.debt_to_assets_pct,0)
        self.assertEqual(r.closing.equity_to_assets_pct,100)
        self.assertEqual(r.return_on_equity_pct,-10)
        self.assertEqual(r.return_on_assets_pct,-10)

    def test_equity_crossing_zero(self):
        r=financial_diagnosis(BalanceSheet(10,0,20,0),BalanceSheet(100,0,0,0),
                              gross_revenue=100,net_farm_income=20)
        self.assertGreater(r.average_equity,0)
        self.assertIsNone(r.return_on_equity_pct)

    def test_invalid_and_exact_cents(self):
        for x in (-1,True,"NaN",".001","1e16"):
            with self.assertRaises(ValueError): BalanceSheet(x,0,0,0)
        s=BalanceSheet(".10",".20",".05",0)
        self.assertEqual(balance_position(s).equity,D(".25"))
        with self.assertRaises(ValueError): financial_diagnosis(s,s,gross_revenue=0,net_farm_income=0,interest_expense=-1)
