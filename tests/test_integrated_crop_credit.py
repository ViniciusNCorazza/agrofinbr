"""Tests for multi-month crop scheduling and economic-to-cash integration."""
from decimal import Decimal as D, localcontext
import unittest

from agrofinbr import (
    CashMonth,
    budget_csv,
    crop_season,
    integrated_crop_credit_plan,
    parse_budget_csv,
    scheduled_crop_cash_budget,
    seasonal_credit,
)


class IntegratedCropCreditTests(unittest.TestCase):
    def test_scheduled_crop_cash_budget_exact_cents_and_ties(self):
        rows = scheduled_crop_cash_budget(
            "1000.01",
            "100.01",
            receipt_schedule={6: "50", 8: "50"},
            operating_schedule={1: "33.33", 2: "33.33", 3: "33.34"},
        )
        self.assertEqual(rows[5].receipts, D("500.01"))
        self.assertEqual(rows[7].receipts, D("500.00"))
        self.assertEqual(sum(x.receipts for x in rows), D("1000.01"))
        self.assertEqual(rows[0].operating_costs, D("33.33"))
        self.assertEqual(rows[1].operating_costs, D("33.33"))
        self.assertEqual(rows[2].operating_costs, D("33.35"))
        self.assertEqual(sum(x.operating_costs for x in rows), D("100.01"))
        self.assertEqual(parse_budget_csv(budget_csv(rows)), rows)

        tie_rows = scheduled_crop_cash_budget(
            "1.01", "0.00",
            receipt_schedule={1: 25, 2: 25, 3: 25, 4: 25},
            operating_schedule={1: 100},
        )
        self.assertEqual([x.receipts for x in tie_rows[:4]], [D("0.26"), D("0.25"), D("0.25"), D("0.25")])

        zero_rows = scheduled_crop_cash_budget(
            0, 0, receipt_schedule={6: 100}, operating_schedule={1: 100}
        )
        self.assertEqual(sum(x.receipts + x.operating_costs for x in zero_rows), 0)

    def test_scheduled_crop_cash_budget_validation(self):
        valid = {"receipt_schedule": {6: 100}, "operating_schedule": {1: 100}}
        for bad in (
            {},
            {13: 100},
            {0: 100},
            {True: 100},
            {1: 0, 2: 100},
            {1: 50},
            {1: 60, 2: 50},
            {1: True},
            {1: -10, 2: 110},
        ):
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                scheduled_crop_cash_budget(100, 50, **(valid | {"receipt_schedule": bad}))

    def test_integrated_crop_credit_partial_horizon_and_noncash_separation(self):
        season = crop_season(
            area_ha=100,
            sold_yield_per_ha=60,
            unit_price=120,
            coe_per_ha=4000,
            cot_additions_per_ha=500,
            ct_additions_per_ha=300,
            yield_change_pct=-25,
            price_change_pct=-10,
            coe_change_pct=15,
        )
        loan = seasonal_credit(200000, 12, 12, 12, 2)
        taxes = tuple(
            CashMonth(0, 0, taxes_withdrawals=D("2000.00"), capital_spending=D("1000.00"))
            for _ in range(12)
        )
        plan = integrated_crop_credit_plan(
            season,
            receipt_schedule={4: 40, 6: 30},
            operating_payment_schedule={1: 50, 2: 30},
            credit=loan,
            release_month=1,
            include_disbursement=True,
            opening_cash=50000,
            minimum_reserve=20000,
            other_months=taxes,
        )
        # Base: revenue 720,000; 70% in horizon -> 504,000; deferred -> 216,000.
        # COE 400,000; 80% in horizon -> 320,000; excluded -> 80,000; noncash COT+CT -> 80,000.
        self.assertEqual(plan.receipt_horizon_pct, 70)
        self.assertEqual(plan.operating_horizon_pct, 80)
        self.assertEqual(plan.base_cash_receipts, D("504000.00"))
        self.assertEqual(plan.base_deferred_or_noncash_revenue, D("216000.00"))
        self.assertEqual(plan.base_cash_operating_payments, D("320000.00"))
        self.assertEqual(plan.base_excluded_coe, D("80000.00"))
        self.assertEqual(plan.base_noncash_cot_ct_additions, D("80000.00"))

        self.assertEqual(plan.months_base[3].receipts, D("288000.00"))
        self.assertEqual(plan.months_base[5].receipts, D("216000.00"))
        self.assertEqual(plan.months_base[0].operating_costs, D("200000.00"))
        self.assertEqual(plan.months_base[1].operating_costs, D("120000.00"))
        self.assertEqual(plan.months_base[0].financing_inflows, D("200000.00"))
        self.assertEqual(plan.months_base[11].debt_service, D("124000.00"))
        self.assertEqual(plan.credit_component.payments_after_horizon, 1)
        self.assertEqual(plan.credit_component.debt_service_after_horizon, D("112000.00"))

        # Stress: yield 45 * price 108 * 100 ha = 486,000 -> 70% = 340,200; COE 460,000 -> 80% = 368,000.
        # Debt service and disbursement remain fixed at contractual credit values.
        self.assertEqual(plan.stress_cash_receipts, D("340200.00"))
        self.assertEqual(plan.stress_cash_operating_payments, D("368000.00"))
        self.assertEqual(plan.stress_liquidity.debt_service, plan.base_liquidity.debt_service)
        self.assertEqual(plan.stress_liquidity.financing_inflows, plan.base_liquidity.financing_inflows)
        self.assertEqual(plan.base_liquidity.taxes_withdrawals, D("24000.00"))
        self.assertEqual(plan.base_liquidity.capital_spending, D("12000.00"))

        # Exact CSV roundtrip for both scenarios.
        self.assertEqual(parse_budget_csv(budget_csv(plan.months_base)), plan.months_base)
        self.assertEqual(parse_budget_csv(budget_csv(plan.months_stress)), plan.months_stress)

    def test_total_crop_failure_and_no_credit_no_auto_funding(self):
        season = crop_season(50, 60, 120, 4000, yield_change_pct=-100)
        plan = integrated_crop_credit_plan(
            season,
            receipt_schedule={6: 100},
            operating_payment_schedule={1: 50, 2: 50},
            opening_cash=10000,
            minimum_reserve=5000,
        )
        self.assertIsNone(plan.credit_component)
        self.assertEqual(plan.stress_cash_receipts, 0)
        self.assertEqual(plan.stress_liquidity.financing_inflows, 0)
        self.assertIsNone(plan.stress_liquidity.coverage_ratio)
        self.assertLess(plan.stress_liquidity.minimum_cash, 0)
        self.assertGreater(plan.stress_liquidity.required_opening_cash, 10000)

    def test_low_precision_invariance_and_validation_errors(self):
        season = crop_season(10, 55, 115, 3500)
        loan = seasonal_credit(50000, 10, 12, 12, 1)
        with localcontext() as ctx:
            ctx.prec = 6
            plan = integrated_crop_credit_plan(
                season,
                receipt_schedule={5: "33.33", 6: "33.33", 7: "33.34"},
                operating_payment_schedule={1: "50", 2: "50"},
                credit=loan,
                release_month=1,
                include_disbursement=False,
            )
        self.assertEqual(plan.base_cash_receipts, D("63250.00"))
        self.assertEqual(plan.base_liquidity.financing_inflows, 0)

        with self.assertRaises(ValueError):
            integrated_crop_credit_plan("invalid", receipt_schedule={1: 100}, operating_payment_schedule={1: 100})
        with self.assertRaises(ValueError):
            integrated_crop_credit_plan(season, receipt_schedule={1: 100}, operating_payment_schedule={1: 100}, release_month=1)
        with self.assertRaises(ValueError):
            integrated_crop_credit_plan(season, receipt_schedule={1: 100}, operating_payment_schedule={1: 100}, credit=loan)
        bad_other = tuple(CashMonth(1 if i == 0 else 0, 0) for i in range(12))
        with self.assertRaises(ValueError):
            integrated_crop_credit_plan(season, receipt_schedule={1: 100}, operating_payment_schedule={1: 100}, other_months=bad_other)
