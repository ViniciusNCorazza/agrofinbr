import csv
import json
import unittest
from dataclasses import replace
from datetime import date
from decimal import Decimal, ROUND_DOWN, localcontext
from importlib import import_module
from io import StringIO
from contextlib import redirect_stderr, redirect_stdout
import os
from pathlib import Path
import subprocess
import sys
from unittest.mock import patch

from agrofinbr import (Observation, DataSourceError, RuralCreditMonth, RuralCreditYear,
                       RuralCreditCropYear, rural_credit_year, rural_credit_crop_year,
                       credit_csv, rural_credit_report_html)
from agrofinbr.cli import main

YEAR = 2024
D = Decimal
credit_module = import_module("agrofinbr.credit")
cli_module = import_module("agrofinbr.cli")


def synthetic_series(code, multiplier=1):
    return [Observation(date(YEAR, m, 1), D(m * multiplier), code, "BRL million")
            for m in range(1, 13)]


class CreditTests(unittest.TestCase):
    def setUp(self):
        self.flows = synthetic_series(20701)
        self.stocks = synthetic_series(20609, 10)

    def test_totals_distinguish_flows_from_stocks(self):
        with patch.object(credit_module, "sgs", side_effect=[self.flows[::-1], self.stocks]):
            r = rural_credit_year(YEAR)
        self.assertEqual(r.total_originations_brl_million, D(78))
        self.assertEqual(r.year_end_balance_brl_million, D(120))
        self.assertEqual(r.months[0].month, date(YEAR, 1, 1))
        self.assertEqual(len(r.months), 12)

    def test_crop_year_straddles_calendar_and_uses_only_june_balance(self):
        def points(code):
            return [Observation(date(2024 if m >= 7 else 2025, m, 1), D(m), code, "BRL million")
                    for m in range(1, 13)]
        with patch.object(credit_module, "sgs", side_effect=[points(20701), points(20609)]) as source:
            report = rural_credit_crop_year(2024, timeout=8)
        self.assertEqual((report.start_year, report.end_year), (2024, 2025))
        self.assertEqual(report.total_originations_brl_million, 78)
        self.assertEqual(report.june_balance_brl_million, 6)
        self.assertEqual(source.call_count, 2)
        for call in source.call_args_list:
            self.assertEqual(call.args[1:], (date(2024, 7, 1), date(2025, 6, 30)))
            self.assertEqual(call.kwargs, {"timeout": 8})
        rows = list(csv.reader(StringIO(credit_csv(report))))
        self.assertEqual(rows[1], ["2024-07-01", "7", "7"])
        self.assertEqual(rows[7], ["2025-01-01", "1", "1"])
        self.assertEqual(rows[12], ["2025-06-01", "6", "6"])
        for flag in ([], ["--csv"]):
            output = StringIO()
            with patch.object(cli_module, "rural_credit_crop_year", return_value=report), redirect_stdout(output):
                self.assertEqual(main(["credit-year", "2024", "--crop-year", *flag]), 0)
            if flag:
                self.assertEqual(output.getvalue(), credit_csv(report))
            else:
                payload = json.loads(output.getvalue())
                self.assertEqual(payload["june_balance_brl_million"], "6")
                self.assertNotIn("year_end_balance_brl_million", payload)

    def test_crop_year_cutoff_and_first_period(self):
        with patch.object(credit_module, "sgs", return_value=[]) as source:
            with patch.object(credit_module, "_today", return_value=date(2026, 6, 30)):
                for bad in (2010, True, "2025", 2025, 2026, 10000):
                    with self.assertRaises(ValueError):
                        rural_credit_crop_year(bad)
                source.assert_not_called()
            with patch.object(credit_module, "_today", return_value=date(2026, 7, 1)):
                for year in (2011, 2025):
                    with self.assertRaisesRegex(DataSourceError, f"{year+1}-06"):
                        rural_credit_crop_year(year)

    def test_calendar_day_is_not_rewritten(self):
        wrong = Observation(date(YEAR, 5, 17), D(5), 20701, "BRL million")
        self.flows[4] = wrong
        with patch.object(credit_module, "sgs", return_value=self.flows):
            with self.assertRaises(DataSourceError):
                rural_credit_year(YEAR)

    def test_reject_bad_sgs_metadata_before_aggregation(self):
        rows = [{"data": f"01/{m:02d}/2024", "valor": "1.25"} for m in range(1, 13)]
        for bad in (rows + [rows[3]],
                    [dict(rows[0], data="17/01/2024"), *rows[1:]],
                    [dict(rows[0], valor="1e99999999"), *rows[1:]]):
            for pair in ([rows, bad], [bad, rows]):
                with patch("agrofinbr.bcb.get_json", side_effect=pair):
                    with self.assertRaises(DataSourceError):
                        rural_credit_year(YEAR)

    def test_missing_month(self):
        with patch.object(credit_module, "sgs", return_value=self.flows[:-1]):
            with self.assertRaisesRegex(DataSourceError, "missing months"):
                rural_credit_year(YEAR)

    def test_duplicate_month(self):
        with patch.object(credit_module, "sgs", return_value=self.flows + self.flows[:1]):
            with self.assertRaisesRegex(DataSourceError, "duplicate"):
                rural_credit_year(YEAR)

    def test_wrong_series(self):
        with patch.object(credit_module, "sgs", return_value=self.stocks):
            with self.assertRaises(DataSourceError):
                rural_credit_year(YEAR)

    def test_invalid_year(self):
        for year in (True, 2011, date.today().year, "2024"):
            with self.subTest(year=year), self.assertRaises(ValueError):
                rural_credit_year(year)

    def test_csv_export_and_cli(self):
        with patch.object(credit_module, "sgs", side_effect=[self.flows, self.stocks]):
            report = rural_credit_year(YEAR)
        rows = list(csv.DictReader(StringIO(credit_csv(report))))
        self.assertEqual(len(rows), 12)
        self.assertEqual(rows[-1]["balance_sgs_20609_brl_million"], "120")
        output = StringIO()
        with patch.object(cli_module, "rural_credit_year", return_value=report), redirect_stdout(output):
            self.assertEqual(main(["credit-year", "2024", "--csv"]), 0)
        self.assertEqual(output.getvalue(), credit_csv(report))

    def test_credit_report_rejects_month_and_totals_mismatches(self):
        calendar = tuple(RuralCreditMonth(date(2024, m, 1), D(m), D(10*m)) for m in range(1, 13))
        civil = RuralCreditYear(2024, calendar, D(78), D(120))
        cycle = calendar[6:] + tuple(replace(row, month=row.month.replace(year=2025)) for row in calendar[:6])
        crop = RuralCreditCropYear(2024, 2025, cycle, D(78), D(60))
        for invalid in (
            replace(civil, year=True), replace(civil, year=2025),
            replace(civil, months=(calendar[1], *calendar[1:])),
            replace(civil, months=(calendar[1], calendar[0], *calendar[2:])),
            replace(civil, months=(replace(calendar[0], month=date(2024, 1, 2)), *calendar[1:])),
            replace(civil, total_originations_brl_million=D("78.001")),
            replace(civil, year_end_balance_brl_million=D(780)),
            replace(crop, end_year=2026), replace(crop, months=calendar),
            replace(crop, june_balance_brl_million=D(120)),
        ):
            with self.subTest(invalid=invalid), self.assertRaises(ValueError):
                rural_credit_report_html(invalid)

    def test_credit_report_shares_are_independent_of_caller_precision(self):
        values = (15000, 85000, 10001, 30034, 29027, 15814, 31093, 20345, 12094, 35411, 29078, 30456)
        months = tuple(RuralCreditMonth(date(2024, m, 1), D(v), D(m)) for m, v in enumerate(values, 1))
        report = RuralCreditYear(2024, months, D(sum(values)), D(12))
        normal = rural_credit_report_html(report)
        with localcontext() as ctx:
            ctx.prec = 4
            ctx.rounding = ROUND_DOWN
            self.assertEqual(rural_credit_report_html(report), normal)
        self.assertIn("<td>5,93%</td>", normal)
        self.assertIn("white-space:nowrap", normal)
        self.assertIn('tabindex="0" role="region"', normal)
        self.assertIn("overflow-wrap:anywhere", normal)

    def test_rural_credit_html_report_and_cli(self):
        with patch.object(credit_module, "sgs", side_effect=[self.flows, self.stocks]):
            cal_report = rural_credit_year(YEAR)
        with localcontext() as ctx:
            ctx.prec = 4
            cal_low = rural_credit_report_html(cal_report)
        cal_html = rural_credit_report_html(cal_report)
        self.assertEqual(cal_html, cal_low)
        self.assertTrue(cal_html.startswith("<!doctype html>"))
        self.assertIn("default-src 'none'", cal_html)
        self.assertNotIn("<script", cal_html)
        self.assertEqual(cal_html.count('id="chart-key"'), 1)
        self.assertEqual(cal_html.count('id="chart-scale"'), 1)
        self.assertIn('id="rural-credit-chart"', cal_html)
        for token in (
            "R$ 78,00 mi", "R$ 120,00 mi", "Saldo em dezembro (estoque, SGS 20609)",
            "ODbL 1.0", "nunca deve ser somado", "2024-01", "2024-12",
        ):
            self.assertIn(token, cal_html)

        # Crop-year report (July-June)
        crop_months = tuple(
            RuralCreditMonth(date(2024 if m >= 7 else 2025, m, 1), D(m), D(m))
            for m in (*range(7, 13), *range(1, 7))
        )
        crop_report = RuralCreditCropYear(2024, 2025, crop_months, D(78), D(6))
        crop_html = rural_credit_report_html(crop_report)
        for token in ("2024/2025", "Julho a junho", "Saldo em junho (estoque, SGS 20609)", "R$ 6,00 mi", "2024-07", "2025-06"):
            self.assertIn(token, crop_html)

        # Zero originations (no ZeroDivisionError)
        zero_months = tuple(RuralCreditMonth(date(2024, m, 1), D(0), D(10)) for m in range(1, 13))
        zero_html = rural_credit_report_html(RuralCreditYear(2024, zero_months, D(0), D(10)))
        self.assertIn("Todas as concessões mensais são R$ 0,00 mi.", zero_html)
        self.assertIn("<td>—</td>", zero_html)

        # Validation & XSS
        with self.assertRaises(TypeError):
            rural_credit_report_html({})
        with self.assertRaises(ValueError):
            rural_credit_report_html(RuralCreditYear(2024, cal_report.months[:-1], D(66), D(110)))
        neg_months = (RuralCreditMonth(date(2024, 1, 1), D(-1), D(10)), *cal_report.months[1:])
        with self.assertRaises(ValueError):
            rural_credit_report_html(RuralCreditYear(2024, neg_months, D(77), D(120)))
        nan_months = (RuralCreditMonth(date(2024, 1, 1), D("NaN"), D(10)), *cal_report.months[1:])
        with self.assertRaises(ValueError):
            rural_credit_report_html(RuralCreditYear(2024, nan_months, D(77), D(120)))
        escaped = rural_credit_report_html(cal_report, title="<script>alert(1)</script>")
        self.assertNotIn("<script>alert(1)</script>", escaped)
        self.assertIn("&lt;script&gt;alert(1)&lt;/script&gt;", escaped)
        with self.assertRaises(ValueError):
            rural_credit_report_html(cal_report, title="linha\nquebrada")

        # CLI --html / --title / mutual exclusion
        out = StringIO()
        with patch.object(cli_module, "rural_credit_year", return_value=cal_report), redirect_stdout(out):
            self.assertEqual(main(["credit-year", "2024", "--html", "--title", "Crédito 2024"]), 0)
        self.assertIn("AgroFinBR | Crédito 2024", out.getvalue())

        out_crop = StringIO()
        with patch.object(cli_module, "rural_credit_crop_year", return_value=crop_report), redirect_stdout(out_crop):
            self.assertEqual(main(["credit-year", "2024", "--crop-year", "--html"]), 0)
        self.assertIn("2024/2025", out_crop.getvalue())

        with patch.object(cli_module, "rural_credit_year") as mock_year, redirect_stderr(StringIO()) as err:
            rc = main(["credit-year", "2024", "--title", "Sem html"])
        self.assertNotEqual(rc, 0)
        self.assertIn("--title requires --html", err.getvalue())
        mock_year.assert_not_called()

        with redirect_stderr(StringIO()), self.assertRaises(SystemExit) as exit_code:
            main(["credit-year", "2024", "--csv", "--html"])
        self.assertEqual(exit_code.exception.code, 2)

        # Subprocess with PYTHONUTF8=0
        env = os.environ.copy()
        env["PYTHONUTF8"] = "0"
        env["PYTHONPATH"] = str(Path(__file__).resolve().parents[1] / "src")
        proc = subprocess.run(
            [
                sys.executable, "-c",
                "import sys; from datetime import date; from decimal import Decimal as D; "
                "from agrofinbr import RuralCreditMonth, RuralCreditYear, rural_credit_report_html; "
                "ms = tuple(RuralCreditMonth(date(2024, m, 1), D(m), D(10*m)) for m in range(1, 13)); "
                "sys.stdout.buffer.write(rural_credit_report_html(RuralCreditYear(2024, ms, D(78), D(120))).encode('utf-8'))",
            ],
            capture_output=True, text=True, encoding="utf-8", env=env, timeout=30,
        )
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertIn("Crédito rural PF — 2024", proc.stdout)
