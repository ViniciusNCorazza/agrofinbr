"""Offline credit import and portable reports. No request reaches the BCB."""
from contextlib import redirect_stderr, redirect_stdout
from dataclasses import replace
from decimal import Decimal, ROUND_DOWN, localcontext
from io import StringIO
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from agrofinbr import (MAX_CREDIT_CSV_BYTES, RuralCreditWindow, credit_csv,
                       read_credit_window, rural_credit_report_html)
from agrofinbr.cli import main


def sample(previous=20000, current=19999, stock=20001):
    rows = ["month,originations_sgs_20701_brl_million,balance_sgs_20609_brl_million"]
    for i in range(24):
        year, month = divmod(i + 10, 12)
        value = previous if i == 0 else current if i == 23 else 0
        rows.append(f"{2023 + year}-{month + 1:02},{value},{previous if i < 12 else stock}")
    return "\r\n".join(rows) + "\r\n"


class CreditWindowCliTests(unittest.TestCase):
    def setUp(self):
        folder = TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.path = Path(folder.name) / "série mensal.csv"
        self.path.write_bytes(sample().encode("utf-8-sig"))
        guard = patch("agrofinbr.credit.sgs", side_effect=AssertionError("Unexpected network request"))
        self.fetch = guard.start()
        self.addCleanup(guard.stop)
        self.local = ["2025", "--end-month", "10", "--from-csv", str(self.path)]

    def invoke(self, args, expected=0):
        out, err = StringIO(), StringIO()
        with redirect_stdout(out), redirect_stderr(err):
            self.assertEqual(main(["credit-year", *args]), expected, err.getvalue())
        if expected:
            self.assertEqual(out.getvalue(), "")
            self.assertNotIn(str(self.path), err.getvalue())
            self.assertTrue(err.getvalue())
            return err.getvalue()
        self.assertEqual(err.getvalue(), "")
        return out.getvalue()

    def test_local_json_csv_and_html(self):
        data = json.loads(self.invoke(self.local))
        self.assertEqual(data["source"], "csv")
        self.assertEqual(data["previous_originations_brl_million"], "20000")
        self.assertEqual(data["months"][0]["month"], "2024-11-01")
        self.assertEqual(data["months"][-1]["month"], "2025-10-01")
        text = self.invoke([*self.local, "--csv"])
        report = read_credit_window(sample(), 2025, 10)
        self.assertIsInstance(report, RuralCreditWindow)
        self.assertEqual(text, credit_csv(report))
        self.assertEqual(len(text.splitlines()), 13)
        page = self.invoke([*self.local, "--html", "--title", "Crédito <teste>"])
        self.assertEqual(page, rural_credit_report_html(report, title="Crédito <teste>"))
        for token in ("Crédito &lt;teste&gt;", "11/2024 a 10/2025", "11/2023 a 10/2024", "Saldo frente a 10/2024",
                      "CSV local", "não foi autenticado", "-0,01%", "+0,01%", "ODbL 1.0", "default-src 'none'"):
            self.assertIn(token, page)
        self.assertNotIn("1º ao último", page)
        self.assertNotIn("Dados consultados no Banco", page)
        with localcontext() as ctx:
            ctx.prec = 3
            ctx.rounding = ROUND_DOWN
            self.assertEqual(page, rural_credit_report_html(report, title="Crédito <teste>"))
        self.fetch.assert_not_called()

    def test_requires_rolling_period_and_rejects_bad_files_without_fallback(self):
        self.assertIn("--end-month", self.invoke(["2025", "--from-csv", str(self.path)], 1))
        self.invoke([*self.local, "--title", "Teste"], 1)
        with redirect_stderr(StringIO()), self.assertRaises(SystemExit):
            main(["credit-year", *self.local, "--crop-year"])
        for bad in (b"", b"\xff", b"a" * (MAX_CREDIT_CSV_BYTES + 1), sample().replace("2024-06", "2024-05").encode()):
            self.path.write_bytes(bad)
            self.invoke([*self.local, "--html"], 1)
        self.invoke(["2025", "--end-month", "10", "--from-csv", str(self.path.parent)], 1)
        self.fetch.assert_not_called()

    def test_online_dispatch_and_dates(self):
        report = replace(read_credit_window(sample(), 2025, 10), source="sgs")
        with patch("agrofinbr.cli.rural_credit_window", return_value=report) as fetch:
            page = self.invoke(["2025", "--end-month", "10", "--html"])
            fetch.assert_called_once_with(2025, 10)
        self.assertIn("Dados consultados no Banco", page)
        for bad in (replace(report, end_month=11), replace(report, end_year=True),
                    replace(report, previous_balance_brl_million=Decimal("NaN")),
                    replace(report, previous_originations_brl_million=Decimal("-1")),
                    replace(report, closing_balance_brl_million=Decimal("20100"))):
            with self.assertRaises(ValueError):
                rural_credit_report_html(bad)

    def test_zero_and_missing_comparisons_are_distinct(self):
        report = read_credit_window(sample(previous=0), 2025, 10)
        zero = rural_credit_report_html(report)
        self.assertEqual(zero.count("sem percentual com base zero"), 2)
        current = read_credit_window(credit_csv(report), 2025, 10)
        short = rural_credit_report_html(current)
        self.assertEqual(short.count("Sem base anterior"), 2)
        self.assertNotIn("base zero", short)
        self.assertNotIn("NaN", short)
