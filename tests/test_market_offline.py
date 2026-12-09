"""Local market viewer regression; all price fixtures are synthetic."""
import base64
import hashlib
from pathlib import Path
import re
import unittest
from scripts.build_market_offline import render_local_market, script_hash, SKIP_HASH


class LocalMarketTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.template=(Path(__file__).resolve().parents[1]/"docs/mercado.html").read_text(encoding="utf-8")

    def setUp(self):
        self.history=["agrofinbr-market-v1",[["boi","PR","BRL/@","producer","monthly","deral",
                     [["2020-01-31","100"],["2020-02-29","110"]]]]]
        self.ipca=["agrofinbr-ipca-v1",[["2020-01","100"],["2020-02","110"]]]

    def render(self,template=None):
        return render_local_market(self.template if template is None else template,
                                   self.history,self.ipca,as_of="2020-03-01")

    def assert_digests(self,html):
        scripts=re.findall(r"<script>([\s\S]*?)</script>",html)
        hashes=["'sha256-"+base64.b64encode(hashlib.sha256(s.encode("utf-8")).digest()).decode("ascii")+"'" for s in scripts]
        policy=re.search(r'<meta http-equiv="Content-Security-Policy" content="([^"]+)">',html).group(1)
        self.assertEqual(re.search(r"(?:^|; )script-src ([^;]+)",policy).group(1).split(),hashes)
        self.assertIn("connect-src 'none'",policy)
        self.assertNotIn("connect-src 'self'",policy)
        return scripts

    def test_valid_local_viewer(self):
        original=re.findall(r"<script>([\s\S]*?)</script>",self.template)
        self.assertEqual(len(original),2)
        html=self.render()
        scripts=self.assert_digests(html)
        self.assertEqual(len(scripts),2)
        self.assertEqual(scripts[1],original[1])
        self.assertEqual(script_hash(scripts[1]),SKIP_HASH)
        self.assertIn('const OFFLINE_HISTORY=["agrofinbr-market-v1"',scripts[0])
        self.assertIn('id="skip-main"',html)
        self.assertIn('id="conteudo-principal" tabindex="-1"',html)
        with self.assertRaises(ValueError):
            render_local_market(self.template,self.history,["agrofinbr-ipca-v1",[["2020-03","110"]]],as_of="2020-03-01")
        self.history[1][0][5]="b3"
        with self.assertRaises(ValueError):
            self.render()

    def test_legacy_single_script_template(self):
        auxiliary=re.findall(r"<script>([\s\S]*?)</script>",self.template)[1]
        legacy=self.template.replace("<script>"+auxiliary+"</script>","").replace(" "+SKIP_HASH,"")
        self.assertEqual(len(self.assert_digests(self.render(legacy))),1)

    def test_rejects_stale_or_unexpected_script_policy(self):
        scripts=re.findall(r"<script>([\s\S]*?)</script>",self.template)
        helper=scripts[1]
        changed=helper+" "
        unknown=self.template.replace("<script>"+helper+"</script>","<script>"+changed+"</script>").replace(SKIP_HASH,script_hash(changed))
        extra="\nvoid 0;\n"
        third=self.template.replace("</body>","<script>"+extra+"</script></body>").replace(SKIP_HASH,SKIP_HASH+" "+script_hash(extra))
        policy=re.search(r'<meta http-equiv="Content-Security-Policy" content="[^"]+">',self.template).group(0)
        for invalid in (
            self.template.replace(SKIP_HASH,"'sha256-invalid'"),
            self.template.replace("<script>"+helper+"</script>","<script>"+changed+"</script>"),
            unknown,third,
            self.template.replace(policy,policy+policy),
            self.template.replace("connect-src 'self'","connect-src *"),
            self.template.replace("script-src ","script-src 'unsafe-inline' "),
            self.template.replace("<script>"+helper,"<script defer>"+helper),
            self.template.replace("const OFFLINE_HISTORY=null,OFFLINE_IPCA=null;","const OFFLINE_HISTORY=null,OFFLINE_IPCA=null;\nconst OFFLINE_HISTORY=null,OFFLINE_IPCA=null;"),
        ):
            with self.subTest(size=len(invalid)), self.assertRaises(ValueError):
                self.render(invalid)
