import csv
import unittest
from datetime import date
from decimal import Decimal
from importlib import import_module
from io import StringIO
from contextlib import redirect_stdout
from unittest.mock import patch

from agrofinbr import Observation, DataSourceError, rural_credit_year, credit_csv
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
