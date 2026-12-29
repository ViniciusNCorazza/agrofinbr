import unittest
from decimal import Decimal as D, localcontext, ROUND_HALF_UP
from contextlib import redirect_stdout, redirect_stderr
from dataclasses import replace
from io import StringIO
from copy import deepcopy
from agrofinbr import (seasonal_credit, seasonal_schedule_csv, apply_debt_schedule,
                       parse_debt_schedule, analyze_project, financing_schedule,
                       financing_dated_schedule_csv, evaluate_investment)
from agrofinbr.cli import main
from test_project import sample


class DebtScheduleTests(unittest.TestCase):
    def test_investment_vs_two_independent_annual_cash_budgets(self):
        # Cash at the beginning of January belongs to t=0. The dated CSV
        # records that funding in the same month as the first instalment.
        activity = ["producao", "activity", [["1500.00"] + ["0.00"] * 5 for _ in range(12)]]
        project = ["agrofinbr-project-v1", [
            [start, "0.00", "0.00", "0.00", "0.00", [deepcopy(activity)]]
            for start in ("2026-01", "2027-01")
        ], []]
        schedule = financing_schedule(24000, 1, 24, "SAC")
        csv = financing_dated_schedule_csv(schedule, "2026-01", include_disbursement=True)
        funded = apply_debt_schedule(project, "credito", csv)
        first, second = analyze_project(funded).periods
        self.assertEqual(first.known_future_debt_service, second.base.debt_service)
        self.assertEqual(second.known_future_debt_service, 0)

        flows = [month for period in (first, second) for month in period.base.rows]
        asset = evaluate_investment([-30000] + [m.cash_before_debt for m in flows], 1)
        equity = evaluate_investment([-6000] + [m.cash_before_debt - m.debt_service for m in flows], 1)
        self.assertEqual(equity.final_cash_flow, first.base.closing_cash + second.base.closing_cash - 30000)
        self.assertEqual(asset.final_cash_flow - equity.final_cash_flow, 3000)
        self.assertEqual((asset.peak_cash_deficit, equity.peak_cash_deficit), (30000, 6000))
        # Discounting at the loan rate gives the disbursement exactly in PV.
        self.assertAlmostEqual(asset.net_present_value, equity.net_present_value, places=25)

    def test_all_payments_and_future_tail(self):
        p=sample()
        s=seasonal_schedule_csv(seasonal_credit(120000,10,12,12,3),
                                "2026-01",include_disbursement=True)
        self.assertEqual(len(parse_debt_schedule(s)),36)
        updated=apply_debt_schedule(p,"credito_1",s)
        r=analyze_project(updated)
        self.assertEqual(r.periods[0].base.closing_cash,614000)
        self.assertEqual(r.periods[0].known_future_debt_service,92000)
        self.assertEqual(r.periods[1].base.debt_service,48000)
        self.assertEqual(r.periods[1].known_future_debt_service,44000)
        self.assertEqual(updated,apply_debt_schedule(updated,"credito_1",s))
        self.assertEqual(p[0],"agrofinbr-project-v1")

    def test_overlap_and_incomplete(self):
        p=sample()
        s=seasonal_schedule_csv(seasonal_credit(100,0,12,12,3),
                                "2026-01",include_disbursement=False)
        for date in ("2026-12","2028-01"):
            b=deepcopy(p);b[1][1][0]=date
            with self.assertRaises(ValueError): apply_debt_schedule(b,"novo",s)
        with self.assertRaises(ValueError): apply_debt_schedule(p,"safra_1",s)
        with self.assertRaises(ValueError): parse_debt_schedule(s.replace("2026-02","2026-03"))
        with self.assertRaises(ValueError): parse_debt_schedule(s.replace("0.00","=1+1",1))
        with self.assertRaises(ValueError): apply_debt_schedule(p,"novo",s.replace("2026-01","2025-01"))

    def test_zero_and_rounding(self):
        s=seasonal_schedule_csv(seasonal_credit(100,0,1,1,3),"2026-12",
                                include_disbursement=False)
        rows=parse_debt_schedule(s)
        self.assertEqual([x[1] for x in rows],[D("33.33")]*3)
        self.assertEqual(sum(x[2] for x in rows),0)
        # Row-level simulated payment rounding, not contractual final adjustment.
        self.assertEqual(sum(x[1] for x in rows),D("99.99"))

    def test_seasonal_export_invariant_under_decimal_context(self):
        report = seasonal_credit("1000000000.12", 0, 1, 1, 1)
        expected = seasonal_schedule_csv(report, "2026-01", include_disbursement=True)
        with localcontext() as ctx:
            ctx.prec = 6
            self.assertEqual(seasonal_schedule_csv(report, "2026-01",
                                                   include_disbursement=True), expected)
        self.assertIn("2026-01,1000000000.12,1000000000.12", expected)

    def test_sac_dated_project_integration(self):
        report = financing_schedule(24000, 1, 24, "SAC")
        csv = financing_dated_schedule_csv(report, "2026-07", include_disbursement=True)
        rows = parse_debt_schedule(csv)
        self.assertEqual(len(rows), 24)
        self.assertIn("2026-07,1240.00,24000.00", csv)
        self.assertIn("2028-06,1010.00,0.00", csv)
        original = sample()
        updated = apply_debt_schedule(original, "credito_1", csv)
        result = analyze_project(updated)
        a, b = result.periods
        self.assertEqual(a.known_future_debt_service, D("19710.00"))
        self.assertEqual(b.known_future_debt_service, D("6210.00"))
        self.assertEqual(b.base.debt_service, D("13500.00"))
        self.assertEqual(b.base.closing_cash, D("186500.00"))
        self.assertEqual(a.base.debt_service, D("19290.00"))  # 7290 + existing 12000
        self.assertEqual(a.base.financing_inflows, D("34000.00"))
        self.assertEqual(updated, apply_debt_schedule(updated, "credito_1", csv))
        self.assertEqual(original[0], "agrofinbr-project-v1")
        self.assertEqual(a.base.debt_service, a.stress.debt_service)
        self.assertEqual(b.base.debt_service, b.stress.debt_service)

    def test_price_dated_and_explicit_disbursement(self):
        report = financing_schedule(12000, 1, 12, "PRICE")
        include = financing_dated_schedule_csv(report, "2026-12", include_disbursement=True)
        exclude = financing_dated_schedule_csv(report, "2026-12", include_disbursement=False)
        inc, exc = parse_debt_schedule(include), parse_debt_schedule(exclude)
        self.assertEqual(len(inc), 12)
        self.assertIn("2027-11,", include)
        self.assertEqual(inc[0][2], D(12000))
        self.assertTrue(all(x[2] == 0 for x in exc))
        self.assertEqual([x[:2] for x in inc], [x[:2] for x in exc])
        with localcontext() as ctx:
            ctx.prec = 50
            # Independent annuity present-value identity, then payment rounding.
            discount_sum = sum((D("1.01") ** -i for i in range(1, 13)), D(0))
            payment = (D(12000) / discount_sum).quantize(D(".01"), rounding=ROUND_HALF_UP)
        self.assertTrue(all(x[1] == payment for x in inc))
        with localcontext() as ctx:
            ctx.prec = 6
            self.assertEqual(financing_dated_schedule_csv(report, "2026-12",
                                                          include_disbursement=True), include)

    def test_dated_financing_boundaries(self):
        report = financing_schedule(60000, 0, 600, "SAC")
        self.assertEqual(len(parse_debt_schedule(financing_dated_schedule_csv(
            report, "2150-01", include_disbursement=False))), 600)
        for bad_date in ("2150-02", "2026-13", "1899-12"):
            with self.subTest(date=bad_date), self.assertRaises(ValueError):
                financing_dated_schedule_csv(report, bad_date, include_disbursement=True)
        for bad_choice in (None, 1, "include"):
            with self.subTest(choice=bad_choice), self.assertRaises(ValueError):
                financing_dated_schedule_csv(report, "2026-01", include_disbursement=bad_choice)
        for bad_report in (seasonal_credit(100, 0, 1, 1, 1),
                           replace(report, installments=report.installments[:-1]),
                           replace(report, installments=(replace(report.installments[0], month=True),)
                                   + report.installments[1:])):
            with self.assertRaises(ValueError):
                financing_dated_schedule_csv(bad_report, "2026-01", include_disbursement=True)
        with self.assertRaises(ValueError):
            financing_dated_schedule_csv(financing_schedule("1000000000000", 100, 1, "SAC"),
                                          "2026-01", include_disbursement=True)

    def test_dated_financing_cli(self):
        args = ["dated-financing", "24000", "1", "24", "--method", "SAC",
                "--release-start", "2026-07", "--disbursement", "include"]
        with redirect_stdout(StringIO()) as out:
            self.assertEqual(main(args), 0)
        self.assertEqual(out.getvalue(), financing_dated_schedule_csv(
            financing_schedule(24000, 1, 24, "SAC"), "2026-07", include_disbursement=True))
        with redirect_stdout(StringIO()), redirect_stderr(StringIO()), self.assertRaises(SystemExit):
            main(args[:4] + args[6:])  # Missing explicit financing method.
