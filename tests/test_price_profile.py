"""Deterministic synthetic tests only; no network or implied market data."""
import unittest
from decimal import Decimal as D
from agrofinbr import historical_price_profiles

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


if __name__ == "__main__":
    unittest.main()
