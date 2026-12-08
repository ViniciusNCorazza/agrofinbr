import unittest
from decimal import Decimal as D
from agrofinbr import CashMonth, cash_liquidity, liquidity_stress


def seasonal():
    return [CashMonth(0, 1000, debt_service=500) for _ in range(5)] + [
        CashMonth(24000, 1000, debt_service=500)] + [
        CashMonth(0, 1000, debt_service=500) for _ in range(6)]


class CashFlowTests(unittest.TestCase):
    def test_positive_annual_coverage_but_cash_shortfall(self):
        r = cash_liquidity(seasonal(), 3000, 1000)
        self.assertEqual(r.receipts, 24000)
        self.assertEqual(r.operating_costs, 12000)
        self.assertEqual(r.debt_service, 6000)
        self.assertEqual(r.cash_before_debt, 12000)
        self.assertEqual(r.coverage_ratio, 2)
        self.assertEqual(r.closing_cash, 9000)
        self.assertEqual(r.minimum_cash, -4500)
        self.assertEqual(r.minimum_cash_month, 5)
        self.assertEqual(r.months_below_reserve, (2, 3, 4, 5))
        self.assertEqual(r.maximum_reserve_shortfall, 5500)
        self.assertEqual(r.required_opening_cash, 8500)

    def test_stress_changes_only_receipts_and_operating_costs(self):
        r = liquidity_stress(seasonal(), 3000, 1000)
        s = r["stress"]
        self.assertEqual(s.receipts, 19200)
        self.assertEqual(s.operating_costs, 13800)
        self.assertEqual(s.debt_service, 6000)
        self.assertEqual(s.coverage_ratio, D("0.9"))
        self.assertEqual(s.closing_cash, 2400)
        self.assertEqual(s.minimum_cash, -5250)
        self.assertEqual(s.required_opening_cash, 9250)

    def test_no_debt_is_undefined_coverage(self):
        r = cash_liquidity([CashMonth(0, 0)] * 12, 50, 100)
        self.assertIsNone(r.coverage_ratio)
        self.assertEqual(r.minimum_cash_month, 0)
        self.assertEqual(r.maximum_reserve_shortfall, 50)
        self.assertEqual(r.required_opening_cash, 100)
        self.assertEqual(r.months_below_reserve, tuple(range(1, 13)))

    def test_financing_inflow_is_not_income_for_coverage(self):
        r = cash_liquidity([CashMonth(100, 20, 10, 30, 50, 1000)] * 12)
        self.assertEqual(r.cash_before_debt, 480)
        self.assertEqual(r.cash_after_debt, -120)
        self.assertEqual(r.coverage_ratio, D("0.8"))
        self.assertEqual(r.closing_cash, 11880)
        self.assertEqual(r.minimum_cash_month, 0)

    def test_reserve_is_not_an_expense(self):
        r = cash_liquidity([CashMonth(100, 50, debt_service=10)] * 12, 0, 1000)
        self.assertEqual(r.closing_cash, 480)
        self.assertEqual(r.maximum_reserve_shortfall, 1000)
        self.assertEqual(r.required_opening_cash, 1000)

    def test_negative_coverage_and_no_auto_funding(self):
        r = cash_liquidity([CashMonth(0, 20, debt_service=10)] * 12)
        self.assertEqual(r.coverage_ratio, -2)
        self.assertEqual(r.closing_cash, -360)
        self.assertEqual(r.required_opening_cash, 360)
        self.assertEqual(r.financing_inflows, 0)

    def test_month_rows_reconcile(self):
        r = cash_liquidity(seasonal(), 3000, 1000)
        self.assertEqual(r.rows[0].opening_cash, 3000)
        for before, after in zip(r.rows, r.rows[1:]):
            self.assertEqual(before.closing_cash, after.opening_cash)
        for row in r.rows:
            self.assertEqual(row.opening_cash + row.net_cash_flow, row.closing_cash)
        self.assertEqual(sum(x.net_cash_flow for x in r.rows) + r.opening_cash, r.closing_cash)

    def test_invalid_inputs(self):
        for data in ([], seasonal()[:11], seasonal()+[CashMonth(0, 0)],
                     [CashMonth(-1, 0)]*12, [CashMonth("NaN", 0)]*12,
                     [CashMonth(0, "1e19")]*12, [1]*12):
            with self.subTest(data=data), self.assertRaises(ValueError):
                cash_liquidity(data)
        for shock in (-101, "NaN", 1001):
            with self.assertRaises(ValueError):
                liquidity_stress(seasonal(), receipts_change_pct=shock)

    def test_iterator_and_decimal_inputs(self):
        r = cash_liquidity((CashMonth("0.20", "0.10", debt_service="0.05")
                            for _ in range(12)), "0.10")
        self.assertEqual(r.closing_cash, D("0.70"))
        self.assertEqual(r.coverage_ratio, 2)
