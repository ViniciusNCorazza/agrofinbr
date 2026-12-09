import unittest
from dataclasses import replace
from decimal import Decimal as D
from agrofinbr import (SuccessionShare, succession_scenario, Triangular, RiskAssumptions,
                       PortfolioActivity, simulate_portfolio_risk, ProjectReport,
                       project_report_html, optimize_farm_plan, PlanActivity, ResourceLimit)
from agrofinbr.cashflow import CashMonth, cash_liquidity
from agrofinbr.project import PeriodReport, Component


def fixed(x):
    return Triangular(x, x, x)


def assumptions(quantity=1000, price=120, variable=75, cost=20000):
    return RiskAssumptions(fixed(quantity), fixed(price), fixed(variable), fixed(cost))


class SuccessionTests(unittest.TestCase):
    def test_independent_reference(self):
        r = succession_scenario(100000, 900000, 200000, debt_due_now=100000,
                                transfer_costs=50000, minimum_reserve=20000,
                                shares=[SuccessionShare("A", 5000, 10000), SuccessionShare("B", 5000, 0)])
        self.assertEqual(r.net_equity_after_costs, 750000)
        self.assertEqual(r.cash_settlements, 375000)
        self.assertEqual(r.in_kind_equivalent, 375000)
        self.assertEqual(r.immediate_cash_uses, 525000)
        self.assertEqual(r.cash_after_immediate_uses, -425000)
        self.assertEqual(r.reserve_shortfall, 445000)

    def test_cent_conservation(self):
        r = succession_scenario("0.05", 0, 0, debt_due_now=0, transfer_costs=0,
                                shares=[SuccessionShare("A", 3333, 5000), SuccessionShare("B", 3333, 5000),
                                        SuccessionShare("C", 3334, 5000)])
        self.assertEqual(sum(x.economic_allocation for x in r.allocations), D(".05"))
        self.assertEqual(r.cash_settlements + r.in_kind_equivalent, D(".05"))
        for x in r.allocations:
            self.assertEqual(x.cash_settlement + x.in_kind_equivalent, x.economic_allocation)

    def test_deficit_and_reserve(self):
        r = succession_scenario(10, 20, 40, debt_due_now=5, transfer_costs=5,
                                minimum_reserve=7, shares=[SuccessionShare("A", 10000, 10000)])
        self.assertEqual(r.patrimonial_deficit, 15)
        self.assertEqual(r.cash_settlements, 0)
        self.assertEqual(r.reserve_shortfall, 7)

    def test_invalid(self):
        for pair in [(True, 0), (10001, 0), (1, -1), (1, 1.5)]:
            with self.assertRaises(ValueError):
                SuccessionShare("A", *pair)
        for shares in ([], [SuccessionShare("A", 9999, 0)],
                       [SuccessionShare("A", 5000, 0), SuccessionShare("A", 5000, 0)]):
            with self.assertRaises(ValueError):
                succession_scenario(1, 2, 3, debt_due_now=0, transfer_costs=0, shares=shares)
        with self.assertRaises(ValueError):
            succession_scenario(1, 2, 3, debt_due_now=4, transfer_costs=0,
                                shares=[SuccessionShare("A", 10000, 0)])


class PortfolioTests(unittest.TestCase):
    def test_exact_deterministic_and_shared_cost_once(self):
        a = PortfolioActivity("A", assumptions())
        b = PortfolioActivity("B", assumptions(cost=50000), 1)
        r = simulate_portfolio_risk([a, b], shared_cost=fixed(3000), target_result=18000, samples=100)
        self.assertEqual(r.summary.mean, 17000)
        self.assertEqual(r.summary.sample_stddev, 0)
        self.assertEqual(r.fraction_below_target, 1)
        self.assertEqual(r.fraction_any_activity_negative, 1)
        self.assertEqual(r.summary.fraction_negative, 0)
        self.assertEqual([x.summary.mean for x in r.activities], [25000, -5000])

    def test_analytic_variance_and_common_shock(self):
        # For triangular(0,1,2), E[X]=1, Var[X]=1/6.
        # For X+Y independent, variance=1/3; for identical ranks, variance=2/3.
        a = RiskAssumptions(Triangular(0, 1, 2), fixed(1), fixed(0), fixed(0))
        private = [PortfolioActivity("A", a), PortfolioActivity("B", a)]
        common = [replace(x, common_shock_weight=1) for x in private]
        for items, variance in [(private, 1/3), (common, 2/3)]:
            r = simulate_portfolio_risk(items, samples=30000, seed=17)
            self.assertAlmostEqual(r.summary.mean, 2, delta=.025)
            self.assertAlmostEqual(r.summary.sample_stddev**2, variance, delta=.025)
        r = simulate_portfolio_risk(common, samples=500, seed=17)
        self.assertEqual(r, simulate_portfolio_risk(common, samples=500, seed=17))
        self.assertEqual(r.activities[0].summary, r.activities[1].summary)
        self.assertAlmostEqual(r.summary.sample_stddev, 2*r.activities[0].summary.sample_stddev)

    def test_packed_storage_matches_previous_list_algorithm(self):
        from math import fsum
        from agrofinbr.risk import _Generator, _outcome, _summary
        a = RiskAssumptions(Triangular(0, 100, 200), Triangular(50, 100, 160),
                            Triangular(10, 35, 60), Triangular(1000, 2000, 5000), -.6)
        items = [PortfolioActivity("A", a, 0), PortfolioActivity("B", a, .5),
                 PortfolioActivity("C", a, 1)]
        shared = Triangular(100, 150, 300)
        target = 5000
        n = 503
        for seed in (1, 17, 42, 4294967295):
            with self.subTest(seed=seed):
                rng = _Generator(seed)
                values = [[] for _ in items]
                totals = []
                negative = 0
                for _ in range(n):
                    common = tuple(rng.next() for _ in range(5))
                    row = []
                    for activity, series in zip(items, values):
                        ranks = common if rng.next() < activity.common_shock_weight else tuple(rng.next() for _ in range(5))
                        outcome = _outcome(activity.assumptions, ranks)
                        series.append(outcome)
                        row.append(outcome)
                    totals.append(fsum(row) - shared._at(rng.next()))
                    negative += any(v < 0 for v in row)
                r = simulate_portfolio_risk(items, shared_cost=shared, target_result=target,
                                            samples=n, seed=seed)
                self.assertEqual(r.summary, _summary(totals))
                self.assertEqual(tuple(x.summary for x in r.activities),
                                 tuple(_summary(v) for v in values))
                self.assertEqual(r.fraction_any_activity_negative, negative/n)
                self.assertEqual(r.fraction_below_target, sum(v<target for v in totals)/n)
                self.assertEqual(r.generator, "xorshift32-portfolio-v1")

    def test_invalid(self):
        a = PortfolioActivity("A", assumptions())
        for weight in (-1, 1.1, True, float("nan")):
            with self.assertRaises(ValueError):
                PortfolioActivity("A", assumptions(), weight)
        for items in ([], [a, a], [a]*21):
            with self.assertRaises(ValueError):
                simulate_portfolio_risk(items)
        for kwargs in ({"samples": 99}, {"seed": 0}, {"shared_cost": 0}, {"target_result": float("inf")}):
            with self.assertRaises(ValueError):
                simulate_portfolio_risk([a], **kwargs)


class ReportTests(unittest.TestCase):
    def test_report_with_all_sections(self):
        months = (CashMonth(100, 70),) * 12
        cash = cash_liquidity(months)
        # Deliberately construct an untrusted code; rendered cells must escape.
        c = Component("<script>alert(1)</script>", "general", months)
        project = ProjectReport((PeriodReport("2026-01", (c,), cash, cash, D(0), ("unknown",)),), ())
        p = simulate_portfolio_risk([PortfolioActivity("A", assumptions())], samples=100)
        s = succession_scenario(1, 2, 3, debt_due_now=0, transfer_costs=0,
                                shares=[SuccessionShare("A", 10000, 0)])
        html = project_report_html(project, portfolio=p, succession=s)
        for content in ("Risco conjunto", "Continuidade patrimonial", "Saldos mensais", "unknown",
                        "R$ 1.200,00", "&lt;script&gt;", 'lang="pt-BR"', "Content-Security-Policy"):
            self.assertIn(content, html)
        self.assertNotIn("<script>", html)
        self.assertNotIn("https://", html)
        self.assertEqual(html, project_report_html(project, portfolio=p, succession=s))
        with self.assertRaises(ValueError):
            project_report_html({})


class IndependentPlanningReference(unittest.TestCase):
    def test_three_resource_manual_upper_bound(self):
        # x+y<=8, y+z<=10, x+z<=12. Adding constraints proves
        # x+y+z<=15; (5,3,7) achieves this bound independently of simplex.
        activities = [PlanActivity("A", 1, 20, (1, 0, 1)),
                      PlanActivity("B", 1, 20, (1, 1, 0)),
                      PlanActivity("C", 1, 20, (0, 1, 1))]
        resources = [ResourceLimit("R1", 8), ResourceLimit("R2", 10), ResourceLimit("R3", 12)]
        result = optimize_farm_plan(activities, resources)
        self.assertEqual(result.objective_value, 15)
        self.assertEqual(result.certified_upper_bound, 15)
        self.assertEqual(tuple(a.units for a in result.allocations), (5, 3, 7))
