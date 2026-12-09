import csv
import json
import os
import subprocess
import sys
from contextlib import redirect_stdout, redirect_stderr
from decimal import Decimal as D
from io import StringIO
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from agrofinbr import (CashMonth, budget_csv, budget_template_csv,
                       parse_budget_csv, read_budget_csv, liquidity_stress, liquidity_csv)
from agrofinbr.cli import main
from agrofinbr.budget_io import MAX_CSV_BYTES


class BudgetIOTests(unittest.TestCase):
    def test_template_roundtrip_and_reference_cash(self):
        text = budget_template_csv()
        rows = parse_budget_csv(text)
        self.assertEqual(len(rows), 12)
        self.assertEqual(rows[5].receipts, D("24000"))
        self.assertEqual(budget_csv(rows), text)
        r = liquidity_stress(rows, 3000, 1000)
        self.assertEqual(r["base"].closing_cash, 9000)
        self.assertEqual(r["stress"].closing_cash, 2400)

    def test_decimal_dialects_and_bom(self):
        rows = [CashMonth(D("0.01"), D("12.34"), D("0.20"))] * 12
        for delimiter in (";", ","):
            text = budget_csv(rows, delimiter=delimiter)
            self.assertEqual(parse_budget_csv(text), tuple(rows))
            self.assertEqual(parse_budget_csv(text.lstrip("\ufeff").replace("\r\n", "\n")), tuple(rows))
        self.assertEqual(parse_budget_csv(budget_csv(rows).replace("12,34", "12.34")), tuple(rows))

    def test_quoted_numeric_cells_and_headers(self):
        original = budget_template_csv().lstrip("\ufeff").strip().splitlines()
        quoted = "\n".join(";".join('"' + cell + '"' for cell in row.split(";")) for row in original)
        self.assertEqual(parse_budget_csv(quoted), parse_budget_csv(budget_template_csv()))

    def test_reject_invalid_cells_and_formula_strings(self):
        original = budget_template_csv()
        for value in ("-1", "=1+1", "+1", "@SUM(1)", "1e3", "1.000,00",
                      "NaN", "1000000000001", "0,001", "", 'x"y', "R$ 100"):
            with self.subTest(value=value), self.assertRaisesRegex(ValueError, "month 1"):
                parse_budget_csv(original.replace("1;0,00;", "1;" + value + ";", 1))

    def test_reject_wrong_header_and_month_order(self):
        original = budget_template_csv()
        with self.assertRaises(ValueError):
            parse_budget_csv(original.replace("recebimentos", "nome_cliente"))
        with self.assertRaisesRegex(ValueError, "month 2"):
            parse_budget_csv(original.replace("\r\n2;", "\r\n1;", 1))
        with self.assertRaises(ValueError):
            parse_budget_csv(original + "13;0;0;0;0;0;0\n")
        with self.assertRaises(ValueError):
            parse_budget_csv(original.replace("\r\n", "\r"))
        with self.assertRaises(ValueError):
            parse_budget_csv(original.replace("1;0,00;", "1;0,00;\x00", 1))

    def test_no_silent_rounding(self):
        for value in (D("1.001"), D("1000000000001")):
            with self.assertRaises(ValueError):
                budget_csv([CashMonth(value, 0)] * 12)

    def test_bounded_input_and_utf8(self):
        with self.assertRaises(ValueError):
            parse_budget_csv("a" * (MAX_CSV_BYTES + 1))
        with TemporaryDirectory() as tmp:
            p = Path(tmp) / "budget.csv"
            p.write_text(budget_template_csv(), encoding="utf-8", newline="")
            self.assertEqual(read_budget_csv(p), parse_budget_csv(budget_template_csv()))
            p.write_bytes(b"\xff")
            with self.assertRaisesRegex(ValueError, "UTF-8"):
                read_budget_csv(p)
            p.write_bytes(b"1" * (MAX_CSV_BYTES + 1))
            with self.assertRaisesRegex(ValueError, "32768"):
                read_budget_csv(p)

    def test_error_does_not_echo_file_path_or_cell_content(self):
        with TemporaryDirectory() as tmp:
            missing = Path(tmp) / "synthetic-private-name.csv"
            with self.assertRaises(ValueError) as cm:
                read_budget_csv(missing)
            self.assertNotIn(str(missing), str(cm.exception))
        with self.assertRaises(ValueError) as cm:
            parse_budget_csv(budget_template_csv().replace("1;0,00;", "1;private-text;", 1))
        self.assertNotIn("private-text", str(cm.exception))

    def test_report_csv_is_numeric_and_complete(self):
        reports = liquidity_stress(parse_budget_csv(budget_template_csv()), 3000, 1000)
        rows = list(csv.DictReader(StringIO(liquidity_csv(reports))))
        self.assertEqual(len(rows), 24)
        self.assertEqual(rows[0]["scenario"], "base")
        self.assertEqual(rows[-1]["scenario"], "stress")
        self.assertEqual(D(rows[-1]["closing_cash"]), 2400)

    def test_cli_template_and_analysis(self):
        with redirect_stdout(StringIO()) as out:
            self.assertEqual(main(["budget-template"]), 0)
        self.assertEqual(out.getvalue(), budget_template_csv())
        with TemporaryDirectory() as tmp:
            p = Path(tmp) / "budget.csv"
            p.write_bytes(budget_template_csv().encode("utf-8"))
            args = ["liquidity", str(p), "--opening-cash", "3000", "--reserve", "1000"]
            with redirect_stdout(StringIO()) as out:
                self.assertEqual(main(args), 0)
            self.assertEqual(D(json.loads(out.getvalue())["base"]["closing_cash"]), 9000)
            with redirect_stdout(StringIO()) as out:
                self.assertEqual(main(args + ["--csv"]), 0)
            self.assertEqual(len(list(csv.DictReader(StringIO(out.getvalue())))), 24)
            p.write_bytes(b"invalid")
            with redirect_stderr(StringIO()) as err, redirect_stdout(StringIO()) as out:
                self.assertEqual(main(args), 1)
            self.assertEqual(out.getvalue(), "")
            self.assertNotIn(str(p), err.getvalue())

    def test_negative_zero_is_canonical(self):
        self.assertEqual(parse_budget_csv(budget_csv([CashMonth(D("-0"), 0)] * 12))[0].receipts, 0)

    def test_cli_budget_template_subprocess_preserves_crlf_and_utf8(self):
        src_dir = str(Path(__file__).resolve().parents[1] / "src")
        env = os.environ.copy()
        existing = env.get("PYTHONPATH", "")
        env["PYTHONPATH"] = src_dir if not existing else src_dir + os.pathsep + existing
        run = subprocess.run(
            [sys.executable, "-m", "agrofinbr", "budget-template"],
            capture_output=True,
            env=env,
            check=False,
        )
        self.assertEqual(run.returncode, 0)
        self.assertTrue(run.stdout.startswith(b"\xef\xbb\xbf"))
        self.assertNotIn(b"\r\r\n", run.stdout)
        self.assertEqual(run.stdout, budget_template_csv().encode("utf-8"))
        with TemporaryDirectory() as tmp:
            p = Path(tmp) / "cli_budget.csv"
            p.write_bytes(run.stdout)
            self.assertEqual(read_budget_csv(p), parse_budget_csv(budget_template_csv()))
