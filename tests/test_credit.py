import csv
import json
import unittest
from datetime import date
from decimal import Decimal
from importlib import import_module
from io import StringIO
from contextlib import redirect_stdout
from unittest.mock import patch

from agrofinbr import (Observation, DataSourceError, rural_credit_year, rural_credit_crop_year,
                       credit_csv)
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
