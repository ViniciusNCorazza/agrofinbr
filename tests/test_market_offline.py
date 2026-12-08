import base64
import hashlib
from pathlib import Path
import re
import unittest
from scripts.build_market_offline import render_local_market

class LocalMarketTests(unittest.TestCase):
    def test_valid_local_viewer(self):
        template=(Path(__file__).resolve().parents[1]/"docs/mercado.html").read_text(encoding="utf-8")
        history=["agrofinbr-market-v1",[["boi","PR","BRL/@","producer","monthly","deral",
                 [["2020-01-31","100"],["2020-02-29","110"]]]]]
        ipca=["agrofinbr-ipca-v1",[["2020-01","100"],["2020-02","110"]]]
        html=render_local_market(template,history,ipca,as_of="2020-03-01")
        script=re.search(r"<script>([\s\S]*?)</script>",html).group(1)
        digest=base64.b64encode(hashlib.sha256(script.encode("utf-8")).digest()).decode("ascii")
        self.assertIn("script-src 'sha256-"+digest+"'",html)
        self.assertIn('const OFFLINE_HISTORY=["agrofinbr-market-v1"',script)
        self.assertIn("connect-src 'none'",html)
        with self.assertRaises(ValueError):
            render_local_market(template,history,["agrofinbr-ipca-v1",[["2020-03","110"]]],as_of="2020-03-01")
        history[1][0][5]="b3"
        with self.assertRaises(ValueError):
            render_local_market(template,history,ipca,as_of="2020-03-01")
