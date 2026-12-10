"""Tests for multi-month crop scheduling and economic-to-cash integration."""
from contextlib import redirect_stderr, redirect_stdout
from decimal import Decimal as D, localcontext
from fractions import Fraction
from random import Random
from io import StringIO
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from agrofinbr import (
    CashMonth,
    budget_csv,
    crop_season,
    integrated_crop_credit_plan,
    integrated_crop_plan_html,
    parse_budget_csv,
    scheduled_crop_cash_budget,
    seasonal_credit,
)
from agrofinbr.cli import main
from agrofinbr.reporting import _money, _number

ROOT = Path(__file__).resolve().parents[1]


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

    def test_scheduled_cash_conserves_cents_under_low_precision(self):
        kwargs = dict(receipt_schedule={1: "50", 12: "50"},
                      operating_schedule={2: "33.333333", 3: "33.333333", 4: "33.333334"})
        expected = scheduled_crop_cash_budget("999999999999.99", "123456789.12", **kwargs)
        for precision in (6, 7, 28):
            with self.subTest(precision=precision), localcontext() as ctx:
                ctx.prec = precision
                actual = scheduled_crop_cash_budget("999999999999.99", "123456789.12", **kwargs)
                self.assertEqual(actual, expected)
        self.assertEqual(expected[0].receipts, D("500000000000.00"))
        self.assertEqual(expected[11].receipts, D("499999999999.99"))
        self.assertEqual(sum(x.receipts for x in expected), D("999999999999.99"))
        self.assertEqual(sum(x.operating_costs for x in expected), D("123456789.12"))
        self.assertEqual(parse_budget_csv(budget_csv(expected)), expected)

    def test_monthly_shares_exact_browser_resolution(self):
        season = crop_season(10, 50, 100, 3000)
        for bad in ({1: "100", 2: "1e-70"},
                    {1: "99.9999999", 2: "0.0000001"},
                    {1: "1e-999999999", 2: "99.999999"}):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    scheduled_crop_cash_budget(100, 50, receipt_schedule=bad,
                                               operating_schedule={1: 100})
                with self.assertRaises(ValueError):
                    integrated_crop_credit_plan(season, receipt_schedule=bad,
                                                operating_payment_schedule={1: 100})
        valid = scheduled_crop_cash_budget("1000000", 0,
                    receipt_schedule={1: "0.000001", 12: "99.999999"},
                    operating_schedule={1: 100})
        self.assertEqual(valid[0].receipts, D("0.01"))
        self.assertEqual(valid[11].receipts, D("999999.99"))

    def test_allocation_against_exact_rational_invariants(self):
        rng = Random(20261210)
        for _ in range(250):
            cents = rng.randrange(100000000000001)
            cuts = sorted(rng.sample(range(1, 100000000), 3))
            weights = [b-a for a,b in zip([0]+cuts, cuts+[100000000])]
            shares = {i: D(w).scaleb(-6) for i,w in enumerate(weights, 1)}
            rows = scheduled_crop_cash_budget(D(cents).scaleb(-2), 0,
                       receipt_schedule=shares, operating_schedule={1: 100})
            actual = [int(row.receipts * 100) for row in rows[:4]]
            exact = [Fraction(cents*w, 100000000) for w in weights]
            self.assertEqual(sum(actual), cents)
            self.assertTrue(all(abs(Fraction(a)-b) < 1 for a,b in zip(actual,exact)))
            self.assertEqual(sum(row.receipts for row in rows[4:]), 0)
            # Independently compare all pairwise remainder priorities.
            floors = [x.numerator // x.denominator for x in exact]
            for i,a in enumerate(actual):
                if a > floors[i]:
                    for j,b in enumerate(actual):
                        if b == floors[j]:
                            self.assertGreaterEqual((exact[i]-floors[i], -i),
                                                    (exact[j]-floors[j], -j))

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

    def test_cli_scheduled_crop_cash_and_subprocess_crlf(self):
        out = StringIO()
        with redirect_stdout(out):
            code = main([
                "scheduled-crop-cash",
                "1000.01",
                "100.01",
                "--receipt-share", "6:50",
                "--receipt-share", "8:50",
                "--operating-share", "1:33.33",
                "--operating-share", "2:33.33",
                "--operating-share", "3:33.34",
            ])
        self.assertEqual(code, 0)
        parsed = parse_budget_csv(out.getvalue())
        self.assertEqual(parsed[5].receipts, D("500.01"))
        self.assertEqual(parsed[7].receipts, D("500.00"))
        self.assertEqual([parsed[i].operating_costs for i in range(3)], [D("33.33"), D("33.33"), D("33.35")])

        env = {**os.environ, "PYTHONPATH": str(ROOT / "src")}
        proc = subprocess.run(
            [
                sys.executable, "-m", "agrofinbr", "scheduled-crop-cash",
                "1000.01", "100.01",
                "--receipt-share", "6:50", "--receipt-share", "8:50",
                "--operating-share", "1:33.33", "--operating-share", "2:33.33", "--operating-share", "3:33.34",
            ],
            cwd=ROOT,
            env=env,
            capture_output=True,
            timeout=15,
        )
        self.assertEqual(proc.returncode, 0, proc.stderr.decode("utf-8", "replace"))
        self.assertNotIn(b"\r\r\n", proc.stdout)
        text = proc.stdout.decode("utf-8")
        self.assertTrue(text.startswith("\ufeffmes;"))
        self.assertEqual(parse_budget_csv(text), parsed)

        for bad_args in (
            ["scheduled-crop-cash", "100", "50", "--receipt-share", "6:50", "--receipt-share", "6:50", "--operating-share", "1:100"],
            ["scheduled-crop-cash", "100", "50", "--receipt-share", "13:100", "--operating-share", "1:100"],
            ["scheduled-crop-cash", "100", "50", "--receipt-share", "6:80", "--operating-share", "1:100"],
            ["scheduled-crop-cash", "100", "50", "--receipt-share", "6", "--operating-share", "1:100"],
        ):
            err = StringIO()
            with self.subTest(bad_args=bad_args), redirect_stderr(err):
                self.assertEqual(main(bad_args), 1)
                self.assertTrue(err.getvalue().strip())

    def test_cli_integrated_crop_plan_json_csv_and_guards(self):
        out = StringIO()
        with redirect_stdout(out):
            code = main([
                "integrated-crop-plan",
                "100", "60", "120", "4000",
                "--cot-additions-per-ha", "500",
                "--ct-additions-per-ha", "300",
                "--receipt-share", "4:40", "--receipt-share", "6:30",
                "--operating-share", "1:50", "--operating-share", "2:30",
                "--opening-cash", "10000", "--minimum-reserve", "5000",
            ])
        self.assertEqual(code, 0)
        payload = json.loads(out.getvalue())
        self.assertIsNone(payload["credit_component"])
        self.assertEqual(payload["base_cash_receipts"], "504000.00")
        self.assertEqual(payload["base_deferred_or_noncash_revenue"], "216000.00")
        self.assertEqual(payload["base_noncash_cot_ct_additions"], "80000")

        with tempfile.TemporaryDirectory() as tmp:
            other_path = Path(tmp) / "other.csv"
            other_rows = tuple(
                CashMonth(0, 0, taxes_withdrawals=D("2000.00"), capital_spending=D("1000.00"))
                for _ in range(12)
            )
            other_path.write_bytes(budget_csv(other_rows).encode("utf-8"))

            env = {**os.environ, "PYTHONPATH": str(ROOT / "src")}
            for scenario in ("base", "stress"):
                proc = subprocess.run(
                    [
                        sys.executable, "-m", "agrofinbr", "integrated-crop-plan",
                        "100", "60", "120", "4000",
                        "--yield-change-pct", "-25", "--price-change-pct", "-10", "--coe-change-pct", "15",
                        "--receipt-share", "4:40", "--receipt-share", "6:30",
                        "--operating-share", "1:50", "--operating-share", "2:30",
                        "--credit-principal", "200000", "--credit-annual-rate-pct", "12",
                        "--credit-first-principal-month", "12", "--credit-interval-months", "12",
                        "--credit-principal-installments", "2", "--credit-release-month", "1",
                        "--credit-disbursement", "include",
                        "--other-months", str(other_path),
                        "--csv", scenario,
                    ],
                    cwd=ROOT,
                    env=env,
                    capture_output=True,
                    timeout=15,
                )
                self.assertEqual(proc.returncode, 0, proc.stderr.decode("utf-8", "replace"))
                self.assertNotIn(b"\r\r\n", proc.stdout)
                rows = parse_budget_csv(proc.stdout.decode("utf-8"))
                self.assertEqual(rows[0].financing_inflows, D("200000.00"))
                self.assertEqual(rows[11].debt_service, D("124000.00"))
                self.assertEqual(sum(r.taxes_withdrawals for r in rows), D("24000.00"))
                expected_rev = D("504000.00") if scenario == "base" else D("340200.00")
                self.assertEqual(sum(r.receipts for r in rows), expected_rev)

            bad_other = Path(tmp) / "bad_other.csv"
            bad_rows = tuple(CashMonth(D("1.00") if i == 0 else D("0.00"), D("0.00")) for i in range(12))
            bad_other.write_bytes(budget_csv(bad_rows).encode("utf-8"))
            err = StringIO()
            with redirect_stderr(err):
                code = main([
                    "integrated-crop-plan", "100", "60", "120", "4000",
                    "--receipt-share", "6:100", "--operating-share", "1:100",
                    "--other-months", str(bad_other),
                ])
            self.assertEqual(code, 1)
            self.assertIn("taxes_withdrawals", err.getvalue())

        err = StringIO()
        with redirect_stderr(err):
            code = main([
                "integrated-crop-plan", "100", "60", "120", "4000",
                "--receipt-share", "6:100", "--operating-share", "1:100",
                "--credit-principal", "10000",
            ])
        self.assertEqual(code, 1)
        self.assertIn("seasonal credit", err.getvalue())

    def test_reporting_negative_money_zero_guard_and_integrated_html(self):
        self.assertEqual(_money(D("-25000")), "-R$ 25.000,00")
        self.assertEqual(_money(D("-0")), "R$ 0,00")
        self.assertEqual(_money(D("-0.001")), "R$ 0,00")
        self.assertNotIn("R$ -", _money(D("-1.23")))
        self.assertEqual(_number(D("-0.00001")), "0,00")
        self.assertEqual(_number(D("-0.004")), "0,00")
        self.assertEqual(_number(D("1234.567")), "1.234,57")

        season = crop_season(100, 60, 120, 4000, cot_additions_per_ha=500, ct_additions_per_ha=300)
        loan = seasonal_credit(200000, 12, 12, 12, 2)
        plan = integrated_crop_credit_plan(
            season,
            receipt_schedule={4: 40, 6: 30},
            operating_payment_schedule={1: 50, 2: 30},
            credit=loan,
            release_month=1,
            include_disbursement=True,
            opening_cash=50000,
            minimum_reserve=20000,
        )
        html = integrated_crop_plan_html(plan)
        self.assertIn("default-src 'none'", html)
        self.assertIn('id="chart-key"', html)
        self.assertIn('id="chart-scale"', html)
        self.assertIn('aria-describedby="chart-key chart-scale"', html)
        self.assertIn("-R$ ", html)
        self.assertNotIn("R$ -", html)
        self.assertIn("R$ 216.000,00", html)
        self.assertIn("R$ 80.000,00", html)
        self.assertIn("R$ 112.000,00", html)

        no_credit_plan = integrated_crop_credit_plan(
            crop_season(1, 0, 0, 0, yield_change_pct=0, price_change_pct=0, coe_change_pct=0),
            receipt_schedule={6: 100},
            operating_payment_schedule={1: 100},
        )
        zero_html = integrated_crop_plan_html(no_credit_plan)
        self.assertIn("Nenhum crédito sazonal incluído neste plano.", zero_html)
        self.assertIn("Escala comum: -R$ 1,00 a R$ 1,00; zero no centro. Todos os saldos são zero.", zero_html)

        with self.assertRaises(ValueError):
            integrated_crop_plan_html("invalid")

        out = StringIO()
        with redirect_stdout(out):
            code = main([
                "integrated-crop-plan", "100", "60", "120", "4000",
                "--receipt-share", "6:100", "--operating-share", "1:100",
                "--html",
            ])
        self.assertEqual(code, 0)
        cli_html = out.getvalue()
        self.assertTrue(cli_html.startswith("<!doctype html>"))
        self.assertIn('id="chart-key"', cli_html)

        with redirect_stderr(StringIO()), self.assertRaises(SystemExit) as cm:
            main([
                "integrated-crop-plan", "100", "60", "120", "4000",
                "--receipt-share", "6:100", "--operating-share", "1:100",
                "--csv", "base", "--html",
            ])
        self.assertEqual(cm.exception.code, 2)
