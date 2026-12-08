import json
from decimal import Decimal
import tempfile
import unittest
from pathlib import Path
from contextlib import redirect_stdout, redirect_stderr
from io import StringIO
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
