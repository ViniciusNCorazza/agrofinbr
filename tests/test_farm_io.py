import json
import os
import subprocess
import sys
from decimal import Decimal
import tempfile
import unittest
from pathlib import Path
from contextlib import redirect_stdout, redirect_stderr
from io import StringIO
import agrofinbr
from agrofinbr import read_whole_farm, read_financial_diagnosis
from agrofinbr.cli import main


class FarmIOTests(unittest.TestCase):
    def test_cli_and_privacy(self):
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp)/"example.json"
            data={"activities":[{"code":"a","external_revenue":100.25,"direct_costs":{"coe":50.25}}]}
            p.write_text(json.dumps(data),encoding="utf-8")
            self.assertEqual(read_whole_farm(p).economic_profit,50)
            with redirect_stdout(StringIO()) as out:
                self.assertEqual(main(["whole-farm",str(p)]),0)
            self.assertEqual(json.loads(out.getvalue())["economic_profit"],"50.00")
            s={"current_assets":100,"noncurrent_assets":200,"current_liabilities":50,"noncurrent_liabilities":100}
            p.write_text(json.dumps({"opening":s,"closing":s,"gross_revenue":100,"net_farm_income":15}),encoding="utf-8")
            self.assertEqual(read_financial_diagnosis(p).return_on_assets_pct,5)
            with redirect_stdout(StringIO()) as out:
                self.assertEqual(main(["financial-diagnosis",str(p)]),0)
            self.assertEqual(Decimal(json.loads(out.getvalue())["return_on_assets_pct"]), Decimal(5))
            for bad in ('{"activities":[],"activities":[]}', '{"activities":NaN}',
                        '{"activities":[],"private_label":"synthetic-secret"}', "x"*131073):
                p.write_text(bad,encoding="utf-8")
                with redirect_stderr(StringIO()) as err,redirect_stdout(StringIO()) as out:
                    self.assertEqual(main(["whole-farm",str(p)]),1)
                self.assertNotIn(str(p),err.getvalue())
                self.assertNotIn("synthetic-secret",err.getvalue())
                self.assertEqual(out.getvalue(),"")

    def test_cli_html_reports_and_errors(self):
        env = {**os.environ, "PYTHONUTF8": "0"}
        env.setdefault("PYTHONPATH", str(Path(agrofinbr.__file__).resolve().parents[1]))
        env.pop("PYTHONIOENCODING", None)
        with tempfile.TemporaryDirectory() as tmp:
            wf_path = Path(tmp) / "whole.json"
            wf_path.write_text(
                json.dumps({"activities": [{"code": "soja", "external_revenue": 100.25, "direct_costs": {"coe": 50.25}}]}),
                encoding="utf-8",
            )
            wf_proc = subprocess.run(
                [sys.executable, "-m", "agrofinbr", "whole-farm", str(wf_path), "--html", "--title", "Fazenda Modelo 2026"],
                env=env, capture_output=True, timeout=15,
            )
            self.assertEqual(wf_proc.returncode, 0, wf_proc.stderr.decode("utf-8", "replace"))
            wf_html = wf_proc.stdout.decode("utf-8")
            self.assertIn("Fazenda Modelo 2026", wf_html)
            self.assertIn("R$ 50,00", wf_html)

            wf_err = subprocess.run(
                [sys.executable, "-m", "agrofinbr", "whole-farm", str(wf_path), "--title", "Sem HTML"],
                env=env, capture_output=True, timeout=15,
            )
            self.assertNotEqual(wf_err.returncode, 0)
            self.assertIn("--title requires --html", wf_err.stderr.decode("utf-8", "replace"))

            diag_path = Path(tmp) / "diag.json"
            s = {"current_assets": 100, "noncurrent_assets": 200, "current_liabilities": 50, "noncurrent_liabilities": 100}
            diag_path.write_text(
                json.dumps({"opening": s, "closing": s, "gross_revenue": 100, "net_farm_income": 15}),
                encoding="utf-8",
            )
            diag_proc = subprocess.run(
                [sys.executable, "-m", "agrofinbr", "financial-diagnosis", str(diag_path), "--html", "--title", "Diagnóstico Safra 2026"],
                env=env, capture_output=True, timeout=15,
            )
            self.assertEqual(diag_proc.returncode, 0, diag_proc.stderr.decode("utf-8", "replace"))
            diag_html = diag_proc.stdout.decode("utf-8")
            self.assertIn("Diagnóstico Safra 2026", diag_html)
            self.assertIn("5,00%", diag_html)

            diag_err = subprocess.run(
                [sys.executable, "-m", "agrofinbr", "financial-diagnosis", str(diag_path), "--title", "Sem HTML"],
                env=env, capture_output=True, timeout=15,
            )
            self.assertNotEqual(diag_err.returncode, 0)
            self.assertIn("--title requires --html", diag_err.stderr.decode("utf-8", "replace"))
