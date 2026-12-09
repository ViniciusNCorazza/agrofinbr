from contextlib import redirect_stdout, redirect_stderr
from io import StringIO
import json
import os
from pathlib import Path
import subprocess
import sys
import unittest

from agrofinbr import parse_study_json
from agrofinbr.cli import main

ROOT = Path(__file__).resolve().parents[1]


class CliTests(unittest.TestCase):
    def test_budget_output(self):
        out = StringIO()
        with redirect_stdout(out):
            code = main(['budget','1000','120','75','20000'])
        self.assertEqual(code, 0)
        self.assertEqual(json.loads(out.getvalue())['operating_result'], '25000')

    def test_invalid_input(self):
        err = StringIO()
        with redirect_stderr(err):
            code = main(['loan','10000','1','0'])
        self.assertEqual(code, 1)
        self.assertIn('months', err.getvalue())

    def test_cli_utf8_subprocess_under_legacy_codepage(self):
        env = {**os.environ, "PYTHONPATH": str(ROOT / "src"), "PYTHONUTF8": "0"}
        env.pop("PYTHONIOENCODING", None)

        html_proc = subprocess.run(
            [sys.executable, "-m", "agrofinbr", "stress", "1000", "120", "75", "20000", "--html"],
            cwd=ROOT,
            env=env,
            capture_output=True,
            timeout=15,
        )
        self.assertEqual(html_proc.returncode, 0, html_proc.stderr.decode("utf-8", "replace"))
        html_text = html_proc.stdout.decode("utf-8")
        self.assertIn("Cenários", html_text)
        self.assertIn("Preço", html_text)

        study_proc = subprocess.run(
            [sys.executable, "-m", "agrofinbr", "study-template"],
            cwd=ROOT,
            env=env,
            capture_output=True,
            timeout=15,
        )
        self.assertEqual(study_proc.returncode, 0, study_proc.stderr.decode("utf-8", "replace"))
        study_text = study_proc.stdout.decode("utf-8")
        study_payload = json.loads(study_text)
        parsed_study = parse_study_json(study_text)
        self.assertEqual(study_payload[0], "agrofinbr-study-v1")
        self.assertEqual(parsed_study[1], "base")

        fin_proc = subprocess.run(
            [sys.executable, "-m", "agrofinbr", "financing", "12000", "1", "12", "--csv"],
            cwd=ROOT,
            env=env,
            capture_output=True,
            timeout=15,
        )
        self.assertEqual(fin_proc.returncode, 0, fin_proc.stderr.decode("utf-8", "replace"))
        self.assertNotIn(b"\r\r\n", fin_proc.stdout)
        self.assertIn("month,opening_balance", fin_proc.stdout.decode("utf-8"))

        json_proc = subprocess.run(
            [sys.executable, "-m", "agrofinbr", "budget", "1000", "120", "75", "20000"],
            cwd=ROOT,
            env=env,
            capture_output=True,
            timeout=15,
        )
        self.assertEqual(json_proc.returncode, 0, json_proc.stderr.decode("utf-8", "replace"))
        self.assertEqual(json.loads(json_proc.stdout.decode("utf-8"))["operating_result"], "25000")
