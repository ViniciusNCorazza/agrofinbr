import json
import os
from pathlib import Path
import subprocess
import sys
import unittest
from dataclasses import replace
from contextlib import redirect_stdout
from io import StringIO

import agrofinbr
from agrofinbr import Triangular, RiskAssumptions, simulate_risk, compare_risks, risk_report_html
from agrofinbr.cli import main
from agrofinbr.risk import _Generator


def constant(x):
    return Triangular(x, x, x)


BASE = RiskAssumptions(Triangular(800, 1000, 1200),
                       Triangular(90, 120, 150), Triangular(65, 75, 95),
                       Triangular(18000, 20000, 24000), -.3)


class RiskTests(unittest.TestCase):
    def test_generator_reference(self):
        rng = _Generator(1)
        self.assertEqual([int(rng.next() * 2**32) for _ in range(5)],
                         [270369, 67634689, 2647435461, 307599695, 2398689233])

    def test_constant_budget_exact(self):
        a = RiskAssumptions(constant(1000), constant(120), constant(75), constant(20000))
        r = simulate_risk(a, samples=100)
        s = r.summary
        for name in ("minimum", "p05", "median", "p95", "maximum", "mean", "lower_5pct_mean"):
            self.assertEqual(getattr(s, name), 25000)
        self.assertEqual(s.sample_stddev, 0)
        self.assertEqual(s.mean_mcse, 0)
        self.assertEqual(s.fraction_positive, 1)
        self.assertEqual(s.fraction_negative, 0)
        self.assertEqual(s.fraction_zero, 0)

    def test_loss_and_zero_distinct(self):
        a = RiskAssumptions(constant(1), constant(1), constant(1), constant(1))
        self.assertEqual(simulate_risk(a, samples=100).summary.fraction_negative, 1)
        b = replace(a, fixed_cost=constant(0))
        self.assertEqual(simulate_risk(b, samples=100).summary.fraction_zero, 1)

    def test_reproducible_and_ordered(self):
        r = simulate_risk(BASE, samples=5000, seed=123)
        self.assertEqual(r, simulate_risk(BASE, samples=5000, seed=123))
        self.assertNotEqual(r.summary, simulate_risk(BASE, samples=5000, seed=124).summary)
        s = r.summary
        self.assertLessEqual(s.minimum, s.lower_5pct_mean)
        self.assertLessEqual(s.lower_5pct_mean, s.p05)
        self.assertLessEqual(s.p05, s.median)
        self.assertLessEqual(s.median, s.p95)
        self.assertLessEqual(s.p95, s.maximum)
        self.assertAlmostEqual(s.fraction_negative + s.fraction_zero + s.fraction_positive, 1)
        self.assertAlmostEqual(s.mean_mcse, s.sample_stddev / 5000**.5)

    def test_triangular_analytic_mean_and_variance(self):
        a = RiskAssumptions(Triangular(0, 1, 2), constant(1), constant(0), constant(0))
        s = simulate_risk(a, samples=50000, seed=17).summary
        self.assertAlmostEqual(s.mean, 1, delta=.012)
        self.assertAlmostEqual(s.sample_stddev, (1/6)**.5, delta=.012)
        self.assertAlmostEqual(s.median, 1, delta=.015)

    def test_coupling_preserves_marginals_and_changes_joint_mean(self):
        a = RiskAssumptions(Triangular(0, 1, 2), Triangular(0, 1, 2), constant(0), constant(0))
        means = [simulate_risk(replace(a, price_quantity_coupling=k), samples=20000, seed=7).summary.mean
                 for k in (-1, 0, 1)]
        for actual, theoretical in zip(means, (5/6, 1, 7/6)):
            self.assertAlmostEqual(actual, theoretical, delta=.025)

    def test_paired_comparison_identical(self):
        r = compare_risks(BASE, BASE, samples=500, seed=8)
        self.assertEqual(r.project_a, r.project_b)
        self.assertEqual(r.difference_b_minus_a.fraction_zero, 1)
        self.assertEqual(r.difference_b_minus_a.sample_stddev, 0)
        self.assertEqual(r.difference_b_minus_a.mean, 0)

    def test_paired_comparison_known_difference(self):
        a = replace(BASE, fixed_cost=constant(20000))
        b = replace(a, fixed_cost=constant(21000))
        r = compare_risks(a, b, samples=2000)
        self.assertAlmostEqual(r.difference_b_minus_a.mean, -1000, delta=1e-8)
        self.assertEqual(r.difference_b_minus_a.fraction_negative, 1)
        self.assertAlmostEqual(r.difference_b_minus_a.sample_stddev, 0, delta=1e-8)
        self.assertEqual(r.project_a, simulate_risk(a, samples=2000))

    def test_edge_modes(self):
        for dist in (Triangular(1, 1, 2), Triangular(1, 2, 2), constant(1)):
            for u in (0, .5, 1):
                self.assertLessEqual(dist.low, dist._at(u))
                self.assertLessEqual(dist._at(u), dist.high)

    def test_bad_inputs(self):
        for values in ((2, 1, 3), (-1, 0, 1), (0, "nan", 1), (0, 1, 1e13), (0, True, 1)):
            with self.subTest(values=values), self.assertRaises(ValueError):
                Triangular(*values)
        for samples, seed in ((99, 1), (50001, 1), (100, 0), (100, 2**32), (True, 1), (100, True)):
            with self.assertRaises(ValueError):
                simulate_risk(BASE, samples=samples, seed=seed)
        for coupling in (-1.01, 1.01, float("inf"), True):
            with self.assertRaises(ValueError):
                replace(BASE, price_quantity_coupling=coupling)

    def test_cli(self):
        with redirect_stdout(StringIO()) as out:
            code = main(["risk", "--quantity", "1000", "1000", "1000",
                         "--price", "120", "120", "120", "--variable-cost", "75", "75", "75",
                         "--fixed-cost", "20000", "20000", "20000", "--samples", "100"])
        self.assertEqual(code, 0)
        r = json.loads(out.getvalue())
        self.assertEqual(r["summary"]["mean"], 25000)
        self.assertEqual(r["generator"], "xorshift32-v1")

    def test_risk_report_html_and_validation(self):
        r = simulate_risk(BASE, samples=1000, seed=123)
        html = risk_report_html(r)
        self.assertIn("default-src 'none'; style-src 'unsafe-inline'; object-src 'none'; base-uri 'none'; form-action 'none'", html)
        self.assertIn('id="chart-key"', html)
        self.assertIn('id="chart-scale"', html)
        self.assertIn('id="risk-chart"', html)
        self.assertIn('tabindex="0" role="region"', html)

        zero_res = simulate_risk(RiskAssumptions(constant(0), constant(0), constant(0), constant(0)), samples=100)
        zero_html = risk_report_html(zero_res, title='Risco <script>alert(1)</script>')
        self.assertIn("Todos os resultados são R$ 0,00.", zero_html)
        self.assertIn("100,00%", zero_html)
        self.assertIn("&lt;script&gt;alert(1)&lt;/script&gt;", zero_html)
        self.assertNotIn("<script>", zero_html)

        with self.assertRaises(ValueError):
            risk_report_html("not-a-risk-result")
        for bad_title in ("", "  ", "bad\ntitle", "x" * 141, 123):
            with self.subTest(bad_title=bad_title), self.assertRaises(ValueError):
                risk_report_html(zero_res, title=bad_title)

    def test_risk_cli_html_and_errors(self):
        env = {**os.environ, "PYTHONUTF8": "0"}
        env.setdefault("PYTHONPATH", str(Path(agrofinbr.__file__).resolve().parents[1]))
        env.pop("PYTHONIOENCODING", None)
        args = [
            sys.executable, "-m", "agrofinbr", "risk",
            "--quantity", "1000", "1000", "1000",
            "--price", "120", "120", "120",
            "--variable-cost", "75", "75", "75",
            "--fixed-cost", "20000", "20000", "20000",
            "--samples", "100",
        ]
        html_proc = subprocess.run(
            args + ["--html", "--title", "Risco Soja 2026"],
            env=env, capture_output=True, timeout=15,
        )
        self.assertEqual(html_proc.returncode, 0, html_proc.stderr.decode("utf-8", "replace"))
        html_out = html_proc.stdout.decode("utf-8")
        self.assertIn("Risco Soja 2026", html_out)
        self.assertIn("R$ 25.000,00", html_out)

        title_err = subprocess.run(args + ["--title", "Sem HTML"], env=env, capture_output=True, timeout=15)
        self.assertNotEqual(title_err.returncode, 0)
        self.assertIn("--title requires --html", title_err.stderr.decode("utf-8", "replace"))
