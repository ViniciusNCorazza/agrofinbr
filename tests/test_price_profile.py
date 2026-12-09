"""Deterministic synthetic tests only; no network or implied market data."""
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from decimal import Decimal as D
import agrofinbr
from agrofinbr import historical_price_profiles, market_profile_html

AS_OF = "2026-12-08"


def sample(points, freq="daily"):
    return ["agrofinbr-market-v1",
            [["milho", "MG", "BRL/sc60kg", "producer", freq, "local",
              [[day, str(price)] for day, price in points]]]]


def run(points, freq="daily", **kwargs):
    return historical_price_profiles(sample(points, freq), as_of=AS_OF, **kwargs)[0]


class PriceProfileTests(unittest.TestCase):
    def test_order_statistics_and_drawdown(self):
        p = run([("2026-01-03", 80), ("2026-01-01", 100), ("2026-01-02", 120)])
        self.assertEqual(p.observations, 3)
        self.assertEqual(p.latest_date, "2026-01-03")
        self.assertEqual(p.last_price, D(80))
        self.assertEqual(p.p10, D(84))
        self.assertEqual(p.median, D(100))
        self.assertEqual(p.p90, D(116))
        self.assertAlmostEqual(float(p.rank_pct), 100/6)
        self.assertAlmostEqual(float(p.maximum_drawdown_pct), 100/3)
        self.assertEqual(p.current_drawdown_pct, p.maximum_drawdown_pct)
        self.assertEqual(p.observed_return_count, 2)
        self.assertAlmostEqual(float(p.observed_return_sd_pct), (20 + 100/3)/(2**.5))

    def test_zero_is_a_valid_statistic(self):
        points = [(f"2026-01-{i:02}", 100) for i in range(1, 13)]
        p = run(points)
        self.assertEqual(p.rank_pct, 50)
        self.assertEqual(p.current_drawdown_pct, 0)
        self.assertEqual(p.maximum_drawdown_pct, 0)
        self.assertEqual(p.observed_return_sd_pct, 0)
        self.assertEqual(p.mean_last_12, 100)

    def test_singleton_omits_inadequate_statistics(self):
        p = run([("2026-01-01", 100)])
        self.assertEqual(p.observations, 1)
        for field in ("rank_pct", "p10", "median", "p90", "mean_last_12",
                      "current_drawdown_pct", "maximum_drawdown_pct",
                      "observed_return_sd_pct"):
            self.assertIsNone(getattr(p, field))
        self.assertEqual(p.observed_return_count, 0)

    def test_gaps_and_recovery(self):
        points = [("2026-01-01", 100), ("2026-01-08", 50),
                  ("2026-02-01", 60), ("2026-02-08", 120)]
        p = run(points, "weekly")
        self.assertEqual(p.observed_return_count, 2)
        self.assertEqual(p.maximum_drawdown_pct, 50)
        self.assertEqual(p.current_drawdown_pct, 0)
        self.assertAlmostEqual(float(p.observed_return_sd_pct), 150/(2**.5))
        irregular = run(points, "irregular")
        self.assertEqual(irregular.observed_return_count, 0)
        self.assertIsNone(irregular.observed_return_sd_pct)

    def test_window_is_anchored_to_latest_not_today(self):
        points = [("2025-01-01", 100), ("2025-01-30", 120),
                  ("2025-01-31", 110), ("2025-02-01", 120)]
        p = run(points, days=2)
        self.assertEqual(p.first_date, "2025-01-30")
        self.assertEqual(p.observations, 3)
        self.assertAlmostEqual(float(p.rank_pct), 200/3)
        self.assertEqual(p.current_drawdown_pct, 0)

    def test_input_validation_is_reused(self):
        for points in [[("2026-01-01", 0)],
                       [("2026-01-01", 1), ("2026-01-01", 2)],
                       [("2026-12-09", 1)]]:
            with self.subTest(points=points), self.assertRaises(ValueError):
                run(points)
        for days in (-1, True, 1.5, 36501):
            with self.subTest(days=days), self.assertRaises(ValueError):
                run([("2026-01-01", 100)], days=days)

    def test_market_profile_html_and_empty_and_validation(self):
        profiles = [
            run([("2026-01-01", 100), ("2026-01-02", 120), ("2026-01-03", 80)]),
            run([("2026-01-01", "95.5")]),
        ]
        html = market_profile_html(profiles)
        self.assertIn("default-src 'none'; style-src 'unsafe-inline'; object-src 'none'; base-uri 'none'; form-action 'none'", html)
        self.assertIn("80,00", html)
        self.assertIn("84,00 / 100,00 / 116,00", html)
        self.assertIn("95,50", html)
        self.assertIn("<td>—</td>", html)
        self.assertIn('tabindex="0" role="region"', html)

        empty_html = market_profile_html([], title='Perfil <script>alert(1)</script>')
        self.assertIn("Nenhuma série de preço foi fornecida", empty_html)
        self.assertNotIn("<table", empty_html)
        self.assertIn("&lt;script&gt;alert(1)&lt;/script&gt;", empty_html)
        self.assertNotIn("<script>", empty_html)

        for bad_profiles in ("bad", b"bad", ["not-a-profile"]):
            with self.subTest(bad_profiles=bad_profiles), self.assertRaises(ValueError):
                market_profile_html(bad_profiles)
        for bad_title in ("", "  ", "bad\ntitle", "x" * 141, 123):
            with self.subTest(bad_title=bad_title), self.assertRaises(ValueError):
                market_profile_html([], title=bad_title)

    def test_market_profile_cli_json_html_and_errors(self):
        env = {**os.environ, "PYTHONUTF8": "0"}
        env.setdefault("PYTHONPATH", str(Path(agrofinbr.__file__).resolve().parents[1]))
        env.pop("PYTHONIOENCODING", None)
        payload = sample([("2026-01-01", 100), ("2026-01-02", 120), ("2026-01-03", 80)])
        with tempfile.TemporaryDirectory() as tmpdir:
            market_path = Path(tmpdir) / "market.json"
            market_path.write_text(json.dumps(payload), encoding="utf-8")

            json_proc = subprocess.run(
                [sys.executable, "-m", "agrofinbr", "market-profile", str(market_path), "--as-of", AS_OF, "--days", "2"],
                env=env, capture_output=True, timeout=15,
            )
            self.assertEqual(json_proc.returncode, 0, json_proc.stderr.decode("utf-8", "replace"))
            rows = json.loads(json_proc.stdout.decode("utf-8"))
            self.assertEqual(len(rows), 1)
            self.assertEqual(rows[0]["observations"], 3)
            self.assertEqual(rows[0]["last_price"], "80")

            html_proc = subprocess.run(
                [sys.executable, "-m", "agrofinbr", "market-profile", str(market_path), "--as-of", AS_OF, "--html", "--title", "Milho MG Histórico"],
                env=env, capture_output=True, timeout=15,
            )
            self.assertEqual(html_proc.returncode, 0, html_proc.stderr.decode("utf-8", "replace"))
            html_out = html_proc.stdout.decode("utf-8")
            self.assertIn("Milho MG Histórico", html_out)
            self.assertIn("84,00 / 100,00 / 116,00", html_out)

            title_err = subprocess.run(
                [sys.executable, "-m", "agrofinbr", "market-profile", str(market_path), "--as-of", AS_OF, "--title", "Sem HTML"],
                env=env, capture_output=True, timeout=15,
            )
            self.assertNotEqual(title_err.returncode, 0)
            self.assertIn("--title requires --html", title_err.stderr.decode("utf-8", "replace"))

            neg_days = subprocess.run(
                [sys.executable, "-m", "agrofinbr", "market-profile", str(market_path), "--as-of", AS_OF, "--days", "-1"],
                env=env, capture_output=True, timeout=15,
            )
            self.assertNotEqual(neg_days.returncode, 0)


if __name__ == "__main__":
    unittest.main()
