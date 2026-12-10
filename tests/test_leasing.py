import json
import os
import subprocess
import sys
import unittest
from contextlib import redirect_stdout
from decimal import Decimal as D
from io import StringIO
from pathlib import Path
import agrofinbr
from agrofinbr import LandPayment, compare_land_payments, leasing_report_html
from agrofinbr.cli import main


class LandTests(unittest.TestCase):
    def setUp(self):
        self.offers=[LandPayment("cash","cash",1800),LandPayment("units","product_units",12),
                     LandPayment("share","revenue_share",20)]

    def test_reference(self):
        r=compare_land_payments(100,60,150,6000,target_per_ha=500,offers=self.offers)
        self.assertEqual(r.revenue_per_ha,9000)
        self.assertEqual(r.available_for_land_per_ha,2500)
        self.assertEqual(r.max_payment_per_ha,2500)
        self.assertAlmostEqual(r.max_product_units_per_ha,D(50)/3)
        self.assertAlmostEqual(r.max_revenue_share_pct,D(250)/9)
        for o in r.offers:
            self.assertEqual(o.payment_per_ha,1800)
            self.assertEqual(o.total_tenant_result,120000)
            self.assertTrue(o.meets_target)
        self.assertEqual([o.break_even_yield for o in r.offers],[52,52,50])

    def test_price_and_yield_change(self):
        r=compare_land_payments(100,45,120,6000,offers=self.offers)
        self.assertIsNone(r.max_payment_per_ha)
        self.assertEqual(r.available_for_land_per_ha,-600)
        self.assertEqual([o.tenant_result_per_ha for o in r.offers],[-2400,-2040,-1680])
        self.assertTrue(all(not o.meets_target for o in r.offers))

    def test_zero_price_and_full_share(self):
        r=compare_land_payments(1,0,0,0,offers=[LandPayment("all","revenue_share",100)])
        self.assertEqual(r.max_payment_per_ha,0)
        self.assertIsNone(r.max_product_units_per_ha)
        self.assertIsNone(r.max_revenue_share_pct)
        self.assertIsNone(r.offers[0].break_even_yield)
        r=compare_land_payments(1,10,10,0,offers=[LandPayment("all","revenue_share",100)])
        self.assertEqual(r.max_revenue_share_pct,100)
        self.assertIsNone(r.offers[0].break_even_yield)

    def test_validation(self):
        for bad in (("a","bad",0),("a","revenue_share",101),("a","cash",-1),("a","cash",True)):
            with self.assertRaises(ValueError): LandPayment(*bad)
        with self.assertRaises(ValueError): compare_land_payments(0,60,150,6000)
        with self.assertRaises(ValueError): compare_land_payments(1,60,150,6000,offers=self.offers+self.offers)
        with self.assertRaises(ValueError): compare_land_payments(1,60,150,6000,offers=None)

    def test_cli(self):
        with redirect_stdout(StringIO()) as out:
            self.assertEqual(main(["land-payments","100","60","150","6000","--target-per-ha","500",
                                   "--offer","cash","cash","1800","--offer","units","product_units","12"]),0)
        self.assertEqual(D(json.loads(out.getvalue())["max_payment_per_ha"]),2500)

    def test_leasing_report_html_and_validation(self):
        rep = compare_land_payments(100, 60, 150, 6000, target_per_ha=500, offers=self.offers)
        html = leasing_report_html(rep)
        self.assertIn("default-src 'none'; style-src 'unsafe-inline'; object-src 'none'; base-uri 'none'; form-action 'none'", html)
        self.assertIn('id="chart-key"', html)
        self.assertIn('id="chart-scale"', html)
        self.assertIn('id="leasing-chart"', html)
        self.assertIn("Fixo em R$/ha", html)
        self.assertIn("Equivalente em produto", html)
        self.assertIn("Participação na receita", html)
        self.assertIn("R$ 120.000,00", html)

        empty_rep = compare_land_payments(10, 45, 120, 6000, offers=())
        empty_html = leasing_report_html(empty_rep, title='Terra <script>alert(1)</script>')
        self.assertNotIn('id="leasing-chart"', empty_html)
        self.assertNotIn("<table", empty_html)
        self.assertIn("Nenhuma proposta de pagamento foi informada", empty_html)
        self.assertIn("Não aplicável", empty_html)
        self.assertIn("&lt;script&gt;alert(1)&lt;/script&gt;", empty_html)
        self.assertNotIn("<script>", empty_html)

        full_share = compare_land_payments(1, 10, 10, 0, offers=[LandPayment("all", "revenue_share", 100)])
        fs_html = leasing_report_html(full_share)
        self.assertIn("Não aplicável", fs_html)
        self.assertIn("Todos os resultados são R$ 0,00.", fs_html)

        with self.assertRaises(ValueError):
            leasing_report_html("not-leasing")
        for bad_title in ("", "  ", "bad\ntitle", "x" * 141, 123):
            with self.subTest(bad_title=bad_title), self.assertRaises(ValueError):
                leasing_report_html(rep, title=bad_title)

    def test_leasing_cli_html_and_errors(self):
        env = {**os.environ, "PYTHONUTF8": "0"}
        env.setdefault("PYTHONPATH", str(Path(agrofinbr.__file__).resolve().parents[1]))
        env.pop("PYTHONIOENCODING", None)

        args = [
            sys.executable, "-m", "agrofinbr", "land-payments",
            "100", "60", "150", "6000", "--target-per-ha", "500",
            "--offer", "cash", "cash", "1800",
            "--offer", "units", "product_units", "12",
        ]
        proc = subprocess.run(args + ["--html", "--title", "Arrendamento 2026"], env=env, capture_output=True, timeout=15)
        self.assertEqual(proc.returncode, 0, proc.stderr.decode("utf-8", "replace"))
        out = proc.stdout.decode("utf-8")
        self.assertIn("Arrendamento 2026", out)
        self.assertIn("R$ 120.000,00", out)

        err = subprocess.run(args + ["--title", "Sem HTML"], env=env, capture_output=True, timeout=15)
        self.assertNotEqual(err.returncode, 0)
        self.assertIn("--title requires --html", err.stderr.decode("utf-8", "replace"))
