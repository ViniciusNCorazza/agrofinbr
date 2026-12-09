import json
import os
from pathlib import Path
import subprocess
import sys
import unittest
from decimal import Decimal as D
import agrofinbr
from agrofinbr import hedge_scenario, hedge_report_html


def run(side="sell", **kw):
    args=dict(contract="BGI",side=side,expected=2000,conservative=1800,actual=1800,
              cover_pct=100,other_net=-450000,future_entry=300,future_exit=250,basis=-10,
              strike=290,premium=8,futures_fee=20,option_fee=20,collateral=3000,
              adverse_move=40,cash_available=50000,target=0)
    args.update(kw)
    return hedge_scenario(**args)


class HedgeTests(unittest.TestCase):
    def test_seller_manual(self):
        r=run()
        self.assertEqual(r.contracts,5)
        self.assertEqual(r.protected_units,1650)
        self.assertEqual(r.unhedged_result,-18000)
        self.assertEqual(r.futures_result,64400)
        self.assertEqual(r.option_result,34700)
        self.assertEqual(r.option_premium_total,13200)
        self.assertEqual(r.futures_cash_stress,81100)
        self.assertEqual(r.futures_cash_shortfall,31100)
        self.assertEqual(r.option_cash_outlay,13300)
        self.assertEqual(r.excess_units,0)
        self.assertAlmostEqual(float(r.max_option_premium_for_target),47900/1650)
        self.assertAlmostEqual(float(r.max_option_premium_vs_unhedged),65900/1650)

    def test_buyer_manual(self):
        r=run("buy",contract="CCM",expected=1000,conservative=900,actual=900,
              other_net=100000,future_entry=65,future_exit=90,basis=5,strike=70,premium=3)
        self.assertEqual(r.contracts,2)
        self.assertEqual(r.unhedged_result,14500)
        self.assertEqual(r.futures_result,36960)
        self.assertEqual(r.option_result,29760)
        self.assertAlmostEqual(float(r.futures_effective_price),95-22460/900)

    def test_rounding_and_overhedge(self):
        r=run(actual=1000)
        self.assertEqual(r.excess_units,650)
        r=run(conservative=100)
        self.assertEqual(r.contracts,0)
        self.assertEqual(r.futures_result,r.unhedged_result)
        self.assertIsNone(r.max_option_premium_for_target)
        r=run(actual=0)
        self.assertIsNone(r.coverage_actual_pct)
        self.assertIsNone(r.futures_effective_price)
        self.assertEqual(r.excess_units,1650)

    def test_rising_and_basis(self):
        r=run(future_exit=350)
        self.assertEqual(r.option_gross_payoff,0)
        self.assertEqual(r.option_result,r.unhedged_result-13300)
        self.assertIsNone(r.max_option_premium_vs_unhedged)
        self.assertEqual(run(basis=-20).futures_result,run().futures_result-18000)

    def test_invalid(self):
        for kw in (dict(expected=0),dict(conservative=2001),dict(cover_pct=101),
                   dict(basis=-251),dict(premium=True),dict(contract="SOY"),
                   dict(premium="0.001"),dict(cash_available=-1)):
            with self.subTest(kw=kw),self.assertRaises(ValueError):
                run(**kw)

    def test_hedge_report_html_seller_buyer_and_overhedge(self):
        seller_html = hedge_report_html(run())
        self.assertIn("default-src 'none'; style-src 'unsafe-inline'; object-src 'none'; base-uri 'none'; form-action 'none'", seller_html)
        self.assertIn('id="chart-key"', seller_html)
        self.assertIn('id="chart-scale"', seller_html)
        self.assertIn('id="hedge-chart"', seller_html)
        self.assertIn("R$ 64.400,00", seller_html)
        self.assertIn("-R$ 18.000,00", seller_html)
        self.assertIn("R$ 34.700,00", seller_html)
        self.assertIn("Put", seller_html)
        self.assertNotIn('class="warn"', seller_html)

        buyer_html = hedge_report_html(
            run("buy", contract="CCM", expected=1000, conservative=900, actual=900,
                other_net=100000, future_entry=65, future_exit=90, basis=5, strike=70, premium=3)
        )
        self.assertIn("Call", buyer_html)
        self.assertIn("sc 60 kg", buyer_html)
        self.assertIn("R$ 36.960,00", buyer_html)

        overhedge_html = hedge_report_html(run(actual=1000))
        self.assertIn('class="warn"', overhedge_html)
        self.assertIn("650,00", overhedge_html)

        zero_actual_html = hedge_report_html(run(actual=0))
        self.assertNotIn("Cobertura sobre realizado", zero_actual_html)
        self.assertIn("exposição física realizada é zero", zero_actual_html)

    def test_hedge_report_html_zero_state_xss_and_validation(self):
        zero_res = hedge_scenario(
            "BGI", "sell", 330, 330, 0, 0, 0, 300, 300, 0,
            300, 0, 0, 0, 0, 0, 0, target=0,
        )
        zero_html = hedge_report_html(zero_res, title='Relatório <script>alert(1)</script>')
        self.assertIn("Todos os resultados são R$ 0,00.", zero_html)
        self.assertIn("&lt;script&gt;alert(1)&lt;/script&gt;", zero_html)
        self.assertNotIn("<script>", zero_html)

        with self.assertRaises(ValueError):
            hedge_report_html("not-a-hedge-result")
        for bad_title in ("", "   ", "ok\nbad", "a" * 141, 123):
            with self.subTest(bad_title=bad_title), self.assertRaises(ValueError):
                hedge_report_html(zero_res, title=bad_title)

    def test_hedge_cli_json_html_and_errors(self):
        env = {**os.environ, "PYTHONUTF8": "0"}
        env.setdefault("PYTHONPATH", str(Path(agrofinbr.__file__).resolve().parents[1]))
        env.pop("PYTHONIOENCODING", None)
        base_args = [
            sys.executable, "-m", "agrofinbr", "hedge",
            "--contract", "BGI", "--side", "sell",
            "--expected", "2000", "--conservative", "1800", "--actual", "1800",
            "--cover-pct", "100", "--other-net", "-450000",
            "--future-entry", "300", "--future-exit", "250", "--basis", "-10",
            "--strike", "290", "--premium", "8",
            "--futures-fee", "20", "--option-fee", "20",
            "--collateral", "3000", "--adverse-move", "40", "--cash-available", "50000",
        ]
        json_proc = subprocess.run(base_args, env=env, capture_output=True, timeout=15)
        self.assertEqual(json_proc.returncode, 0, json_proc.stderr.decode("utf-8", "replace"))
        payload = json.loads(json_proc.stdout.decode("utf-8"))
        self.assertEqual(payload["contracts"], 5)
        self.assertEqual(payload["futures_result"], "64400")
        self.assertEqual(payload["unhedged_result"], "-18000")

        html_proc = subprocess.run(
            base_args + ["--html", "--title", "Safra Boi Gordo 2026"],
            env=env, capture_output=True, timeout=15,
        )
        self.assertEqual(html_proc.returncode, 0, html_proc.stderr.decode("utf-8", "replace"))
        html_out = html_proc.stdout.decode("utf-8")
        self.assertIn("Safra Boi Gordo 2026", html_out)
        self.assertIn("R$ 64.400,00", html_out)

        title_err = subprocess.run(base_args + ["--title", "Sem HTML"], env=env, capture_output=True, timeout=15)
        self.assertNotEqual(title_err.returncode, 0)
        self.assertIn("--title requires --html", title_err.stderr.decode("utf-8", "replace"))

        bad_input = subprocess.run(
            base_args[:-2] + ["--cash-available", "-1"],
            env=env, capture_output=True, timeout=15,
        )
        self.assertNotEqual(bad_input.returncode, 0)
