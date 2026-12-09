"""Synthetic adverse scenarios and maximum supported workloads.

No private files, network, live prices, or wall-clock thresholds. Expected
values come from transparent arithmetic, not snapshots of the implementation.
"""
import unittest
from datetime import date, timedelta
from decimal import Decimal as D

from agrofinbr.cashflow import CashMonth, cash_liquidity
from agrofinbr.crop import crop_season
from agrofinbr.finance import loan_payment
from agrofinbr.livestock import feedlot_budget, dairy_budget
from agrofinbr.market import SCHEMA as MARKET_SCHEMA, MAX_POINTS, market_json, parse_market_json, summarize_market
from agrofinbr.market_history import ipca_from_sidra, real_prices
from agrofinbr.market_intelligence import trade_ratio
from agrofinbr.portfolio import PortfolioActivity, simulate_portfolio_risk
from agrofinbr.project import SCHEMA as PROJECT_SCHEMA, MAX_PERIODS, MAX_COMPONENTS, analyze_project, project_json, parse_project_json
from agrofinbr.risk import Triangular, RiskAssumptions, simulate_risk, compare_risks
from agrofinbr.seasonal_credit import seasonal_credit


class StressRegressionTests(unittest.TestCase):
    def test_crop_total_failure_and_cost_inflation(self):
        r = crop_season(100, 60, 120, 4000, cot_additions_per_ha=500,
                        ct_additions_per_ha=500, yield_change_pct=-100,
                        price_change_pct=0, coe_change_pct=50)
        self.assertEqual(r.base.layers[-1].margin_total, D(220000))
        self.assertEqual(r.stress.total_revenue, D(0))
        self.assertEqual(r.stress.layers[-1].total_cost, D(700000))
        self.assertEqual(r.stress.layers[-1].margin_total, D(-700000))
        self.assertEqual(r.change_in_economic_result, D(-920000))
        self.assertIsNone(r.stress.layers[-1].cost_per_sold_unit)
        self.assertIsNone(r.stress.economic_margin_pct)
        self.assertEqual(r.stress.coverage, "below_coe")

    def test_feedlot_mortality_zero_gain_and_expensive_replacement(self):
        params = dict(heads_placed=100, heads_sold=80, days=100,
                      initial_weight_kg=350, daily_gain_kg=0,
                      carcass_yield_pct=50, purchase_price_per_head=3000,
                      feed_cost_per_head_day=10, other_cost_per_head_day=2,
                      other_lot_cost=5000, sale_price_per_arroba=300,
                      animal_days=9000)
        r = feedlot_budget(**params)
        self.assertEqual(r.loss_pct, D(20))
        self.assertEqual(r.total_cost, D(413000))
        self.assertAlmostEqual(r.gross_revenue, D(280000), places=2)
        self.assertAlmostEqual(r.operating_result, D(-133000), places=2)
        params["purchase_price_per_head"] = 4000
        expensive = feedlot_budget(**params)
        self.assertEqual(expensive.purchase_cost - r.purchase_cost, D(100000))
        self.assertAlmostEqual(expensive.operating_result - r.operating_result, D(-100000), places=2)

    def test_dairy_zero_sales_still_incur_costs(self):
        r = dairy_budget(days=30, average_lactating_cows=50,
                         liters_produced=1000, liters_sold=0,
                         milk_price_per_liter="2.50", feed_cost=5000,
                         other_cost=1000, fixed_cost=2000)
        self.assertEqual(r.operating_result, D(-8000))
        self.assertIsNone(r.cost_per_liter_sold)
        self.assertIsNone(r.break_even_milk_price_per_liter)

    def test_credit_grace_modes_and_principal_reconciliation(self):
        a = seasonal_credit(120000, 12, 12, 12, 3)
        b = seasonal_credit(120000, 12, 12, 12, 3, grace_interest="monthly")
        for schedule in (a, b):
            self.assertEqual(sum(p.amortization for p in schedule.payments), D(120000))
            self.assertEqual(schedule.payments[-1].closing_principal, D(0))
            self.assertEqual([p.month for p in schedule.payments if p.amortization], [12, 24, 36])
        self.assertGreater(a.total_interest, b.total_interest)
        self.assertEqual(a.payments[0].interest, D(14400))
        self.assertTrue(all(p.amortization == 0 for p in b.payments[:11]))

    def test_loan_payment_near_zero_rates(self):
        self.assertEqual(loan_payment(1200, "1e-45", 12), D(100))
        small = loan_payment(1200, "1e-30", 12)
        self.assertGreater(small, D(100))
        self.assertLess(small, D("100.00000000000000000000000000001"))
        self.assertEqual(loan_payment(10000, 1, 12).quantize(D(".01")), D("888.49"))

    def test_debt_cash_shortfall_not_automatic_credit(self):
        rows = [CashMonth(D(0), D(30000), debt_service=D(70000))]
        rows += [CashMonth(D(0), D(0)) for _ in range(10)]
        rows += [CashMonth(D(200000), D(0))]
        r = cash_liquidity(rows, opening_cash=20000, minimum_reserve=10000)
        self.assertEqual(r.minimum_cash, D(-80000))
        self.assertEqual(r.minimum_cash_month, 1)
        self.assertEqual(r.maximum_reserve_shortfall, D(90000))
        self.assertEqual(r.required_opening_cash, D(110000))
        self.assertEqual(r.closing_cash, D(120000))
        self.assertEqual(r.financing_inflows, D(0))
        self.assertEqual(r.coverage_ratio.quantize(D(".01")), D("2.43"))

    def test_market_gaps_units_and_distinct_sources(self):
        points = [["2020-01-01", "100"], ["2020-03-01", "120"]]
        rows = [
            ["soja", "PR", "BRL/sc60kg", "producer", "monthly", "deral", points],
            ["soja", "PR", "BRL/kg", "producer", "monthly", "local", [["2020-03-01", "2"]]],
            ["milho", "PR", "BRL/sc60kg", "producer", "monthly", "deral", [["2020-03-01", "60"]]],
        ]
        data = [MARKET_SCHEMA, rows]
        r = summarize_market(data, as_of="2020-04-01")
        self.assertEqual([x.observations for x in r], [2, 1, 1])
        self.assertEqual(r[0].change_pct, D(20))
        self.assertIsNone(r[1].previous)
        self.assertEqual(trade_ratio(data, 0, 2, as_of="2020-04-01"), (("2020-03-01", D(2)),))
        with self.assertRaises(ValueError):
            trade_ratio(data, 1, 2, as_of="2020-04-01")
        self.assertEqual(real_prices(points, {"2020-01": "100", "2020-02": "120"}, "2020-02"),
                         [["2020-01-01", D(120)], ["2020-03-01", None]])
        with self.assertRaises(ValueError):
            real_prices(points, {"2020-01": "100"}, "2020-02")

    def test_ipca_malformed_rows_fail_as_value_error(self):
        header = {"D1C": "Brasil (Código)", "D2C": "Variável (Código)", "D3C": "Mês (Código)"}
        valid = {"D1C": "1", "D2C": "2266", "D3C": "202001", "V": "100"}
        for bad in (None, [], 42, dict(valid, D3C=202001), dict(valid, D3C=None)):
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                ipca_from_sidra([header, valid, bad], as_of="2020-04-01")

    def test_max_risk_samples_and_extreme_dependence(self):
        variable = Triangular(0, 50, 100)
        constant = Triangular(10, 10, 10)
        positive = RiskAssumptions(variable, variable, constant, constant, 1)
        negative = RiskAssumptions(variable, variable, constant, constant, -1)
        a = simulate_risk(positive, samples=50000, seed=42)
        b = simulate_risk(negative, samples=50000, seed=42)
        self.assertGreater(a.summary.mean, b.summary.mean)
        for r in (a, b):
            s = r.summary
            self.assertLessEqual(s.minimum, s.p05)
            self.assertLessEqual(s.p05, s.median)
            self.assertLessEqual(s.median, s.p95)
            self.assertLessEqual(s.p95, s.maximum)
            self.assertAlmostEqual(s.fraction_negative + s.fraction_zero + s.fraction_positive, 1)
        diff = compare_risks(positive, positive, samples=50000, seed=42).difference_b_minus_a
        self.assertEqual((diff.minimum, diff.maximum, diff.mean), (0, 0, 0))

    def test_joint_activity_shock_and_shared_cost(self):
        # Identical activities with fully shared ranks must move together.
        # No independence-based diversification can appear under that assumption.
        q = Triangular(0, 50, 100)
        price = Triangular(100, 100, 100)
        variable = Triangular(0, 0, 0)
        fixed = Triangular(4000, 4000, 4000)
        a = RiskAssumptions(q, price, variable, fixed)
        items = [PortfolioActivity("soja", a, 1), PortfolioActivity("milho", a, 1)]
        r = simulate_portfolio_risk(items, shared_cost=Triangular(1000, 1000, 1000),
                                    samples=10000, seed=42)
        s = r.activities[0].summary
        self.assertEqual(s, r.activities[1].summary)
        for metric in ("minimum", "p05", "median", "p95", "maximum", "mean", "lower_5pct_mean"):
            self.assertAlmostEqual(getattr(r.summary, metric), 2*getattr(s, metric)-1000, places=6)
        self.assertAlmostEqual(r.summary.sample_stddev, 2*s.sample_stddev, places=6)
        self.assertEqual(r.fraction_any_activity_negative,s.fraction_negative)
        self.assertGreaterEqual(r.summary.fraction_negative,s.fraction_negative)

    def test_market_maximum_supported_observations(self):
        n = MAX_POINTS // 3
        start = date(1995, 1, 1)
        dates = [(start + timedelta(days=i)).isoformat() for i in range(n)]
        rows = [["soja", "PR " + str(j), "BRL/sc60kg", "producer", "daily", "local",
                 [[d, str(j + 1)] for d in reversed(dates)]] for j in range(3)]
        data = [MARKET_SCHEMA, rows]
        text = market_json(data, as_of="2026-12-08")
        r = summarize_market(parse_market_json(text, as_of="2026-12-08"), as_of="2026-12-08")
        self.assertEqual(sum(x.observations for x in r), MAX_POINTS)
        self.assertEqual([x.mean for x in r], [D(1), D(2), D(3)])
        self.assertEqual(r[0].latest_date, dates[-1])
        rows[0][6].append(["2026-12-08", "1"])
        with self.assertRaises(ValueError):
            summarize_market(data, as_of="2026-12-08")

    def test_max_project_round_trip_and_combined_stress(self):
        periods = []
        for y in range(2020, 2020 + MAX_PERIODS):
            parts = [[f"activity_{j}", "activity",
                      [["1000.00", "1200.00", "0.00", "0.00", "0.00", "0.00"] for _ in range(12)],
                      ""] for j in range(MAX_COMPONENTS)]
            periods.append([f"{y}-01", "0.00", "0.00", "-100.00", "100.00", parts])
        data = [PROJECT_SCHEMA, periods, []]
        r = analyze_project(parse_project_json(project_json(data)))
        self.assertEqual(len(r.periods), MAX_PERIODS)
        for p in r.periods:
            self.assertEqual(len(p.components), MAX_COMPONENTS)
            self.assertEqual(p.base.closing_cash, D(-38400))
            self.assertEqual(p.stress.closing_cash, D(-460800))
            self.assertEqual(p.stress.maximum_reserve_shortfall, D(460800))
        periods[0][5].append(["extra", "activity", [["0.00"] * 6 for _ in range(12)], ""])
        with self.assertRaises(ValueError):
            analyze_project(data)


if __name__ == "__main__":
    unittest.main()
