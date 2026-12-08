import unittest
from decimal import Decimal as D
from io import StringIO
from pathlib import Path
from tempfile import TemporaryDirectory
from contextlib import redirect_stdout
from agrofinbr import (CashMonth, crop_cash_budget, credit_cash_budget,
                       replace_budget_columns, cash_liquidity, seasonal_credit,
                       budget_csv, parse_budget_csv)
from agrofinbr.cli import main


class IntegrationTests(unittest.TestCase):
    def test_crop_exact_cents(self):
        a=crop_cash_budget("1000.01","100.01",6,1,3)
        self.assertEqual([x.operating_costs for x in a[:4]],
                         [D("33.34"),D("33.34"),D("33.33"),0])
        self.assertEqual(a[5].receipts,D("1000.01"))
        self.assertEqual(sum(x.operating_costs for x in a),D("100.01"))
        self.assertEqual(parse_budget_csv(budget_csv(a)),a)

    def test_validation(self):
        for args in [(1,1,0,1,3),(1,1,True,1,3),(1,1,6,5,2),
                     (1,"1.001",6,1,3),(-1,1,6,1,3),(1e13,1,6,1,3)]:
            with self.assertRaises(ValueError): crop_cash_budget(*args)

    def test_credit_horizon_and_funding(self):
        report=seasonal_credit(120000,10,6,6,3)
        a=credit_cash_budget(report,release_month=2,include_disbursement=True)
        self.assertEqual(a.months[1].financing_inflows,120000)
        self.assertEqual(a.months[6].debt_service,D("45857.06"))
        self.assertEqual(a.payments_after_horizon,2)
        self.assertEqual(a.debt_service_after_horizon,D("85857.06"))
        b=credit_cash_budget(report,release_month=2,include_disbursement=False)
        self.assertEqual(b.included_disbursement,0)
        self.assertEqual(b.debt_service_in_horizon,a.debt_service_in_horizon)
        self.assertEqual(sum(x.financing_inflows for x in b.months),0)
        with self.assertRaises(ValueError): credit_cash_budget(report,release_month=13,include_disbursement=True)
        with self.assertRaises(ValueError): credit_cash_budget(report,release_month=1,include_disbursement=1)

    def test_replacement_and_reconciliation(self):
        a=crop_cash_budget(900000,500000,6,1,5)
        loan=credit_cash_budget(seasonal_credit(120000,10,12,12,3),
                               release_month=1,include_disbursement=True)
        base=tuple(CashMonth(1,1,2,3,4,5) for _ in range(12))
        b=replace_budget_columns(base,a,"crop")
        combined=replace_budget_columns(b,loan.months,"credit")
        self.assertEqual(combined,replace_budget_columns(combined,loan.months,"credit"))
        self.assertEqual(combined,replace_budget_columns(combined,a,"crop"))
        self.assertEqual(sum(x.taxes_withdrawals for x in combined),24)
        self.assertEqual(sum(x.capital_spending for x in combined),36)
        result=cash_liquidity(combined,100000)
        self.assertEqual(result.receipts,900000)
        self.assertEqual(result.operating_costs,500000)
        self.assertEqual(result.debt_service,52000)
        self.assertEqual(result.financing_inflows,120000)
        self.assertEqual(result.closing_cash,567940)
        self.assertEqual(loan.payments_after_horizon,2)
        self.assertEqual(loan.debt_service_after_horizon,92000)
        with self.assertRaises(ValueError): replace_budget_columns(base,loan.months,"crop")
        with self.assertRaises(ValueError): replace_budget_columns(base,a,"all")

    def test_cli_roundtrip(self):
        with redirect_stdout(StringIO()) as out:
            self.assertEqual(main(["crop-cash","900000","500000","6","1","5"]),0)
        crop=out.getvalue()
        with redirect_stdout(StringIO()) as out:
            self.assertEqual(main(["credit-cash","120000","10","12","12","3",
                                   "--release-month","1","--disbursement","include"]),0)
        credit=out.getvalue()
        with TemporaryDirectory() as d:
            a,b=Path(d)/"a.csv",Path(d)/"b.csv"
            a.write_text(crop,encoding="utf-8",newline="")
            b.write_text(credit,encoding="utf-8",newline="")
            with redirect_stdout(StringIO()) as out:
                self.assertEqual(main(["merge-budget",str(a),str(b),"credit"]),0)
            rows=parse_budget_csv(out.getvalue())
        self.assertEqual(rows[11].debt_service,52000)
        self.assertEqual(rows[5].receipts,900000)
