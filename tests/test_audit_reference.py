"""Independent synthetic checks. No live quotes, official recommendations or network."""
from decimal import Decimal as D
from fractions import Fraction as F
from unittest import TestCase

from agrofinbr.economics import economic_budget
from agrofinbr.hedge import hedge_scenario
from agrofinbr.investment import evaluate_investment, financing_schedule
from agrofinbr.livestock import dairy_budget, feedlot_budget
from agrofinbr.portfolio import PortfolioActivity, simulate_portfolio_risk
from agrofinbr.risk import Triangular, RiskAssumptions, simulate_risk, compare_risks


def constant(n):
    return Triangular(n, n, n)


def budget(*inputs):
    return RiskAssumptions(*map(constant, inputs))


class AuditReference(TestCase):
    def test_sign_and_tie(self):
        for terms in [(100, .29, .19, 10), (10, 1.1, 1, 1), (100, 2.3, 2.1, 20)]:
            result = simulate_risk(budget(*terms), samples=100).summary
            self.assertEqual((result.minimum, result.fraction_zero, result.sample_stddev), (0, 1, 0))
        a = budget(100, .29, .19, 10)
        b = budget(10, 1.1, 1, 1)
        self.assertEqual(compare_risks(a, b, samples=100).difference_b_minus_a.fraction_zero, 1)
        for delta in ("0.0000001", "-0.0000001"):
            small = budget(100, .29, .19, D("10") + D(delta))
            s = simulate_risk(small, samples=100).summary
            self.assertEqual(s.mean, -float(delta))
            self.assertEqual(s.fraction_zero, 0)
            self.assertEqual(s.fraction_negative, int(D(delta) > 0))

    def test_cross_activity_cancellation_and_mixed_draw_order(self):
        a = PortfolioActivity("A", budget(1, .1, 0, 0))
        b = PortfolioActivity("B", budget(1, .2, 0, 0))
        r = simulate_portfolio_risk([a, b], shared_cost=constant(.3), samples=100)
        self.assertEqual(r.summary.fraction_zero, 1)
        random = RiskAssumptions(Triangular(1, 2, 3), constant(10), constant(3), constant(0))
        mixed = compare_risks(a.assumptions, random, samples=500)
        self.assertEqual(mixed.project_b, simulate_risk(random, samples=500))
        self.assertEqual(mixed.project_a.summary.sample_stddev, 0)
        c = PortfolioActivity("C", random)
        left = simulate_portfolio_risk([a, c], samples=500)
        right = simulate_portfolio_risk([PortfolioActivity("A", random), c], samples=500)
        self.assertEqual(left.activities[1].summary, right.activities[1].summary)

    def test_reference_annuity_by_discounted_installments(self):
        for method in ("PRICE", "SAC"):
            for rate in ("0", "0.01", "0.85", "3.5"):
                for n in (1, 12, 120):
                    rows = financing_schedule(250000, rate, n, method).installments
                    # The present value of the payments must return principal.
                    pv = sum(F(row.payment) / (1 + F(rate)/100)**i
                             for i, row in enumerate(rows, 1))
                    self.assertLess(abs(pv - 250000), F(1, 10**20))
                    self.assertEqual(rows[-1].closing_balance, 0)

    def test_investment_known_root_and_payback(self):
        r = evaluate_investment([-100, 55, "60.50"], 10)
        self.assertLess(abs(r.net_present_value), D("1e-25"))
        self.assertLess(abs(r.internal_rate_of_return_pct - 10), D("1e-25"))
        self.assertAlmostEqual(r.simple_payback_periods, 1 + D(45)/D("60.5"))
        self.assertAlmostEqual(r.discounted_payback_periods, 2)

    def test_cost_layers_and_saleable_production(self):
        r = economic_budget(5000, 2000, administrative_expenses=100, working_capital_interest=20,
                            depreciation=500, management_remuneration=80,
                            own_fixed_capital_opportunity=150, own_working_capital_opportunity=50,
                            land_opportunity=100, quantity=200)
        self.assertEqual((r.coe, r.cot, r.ct, r.economic_profit, r.ct_per_unit),
                         (2120, 2700, 3000, 2000, 15))
        milk = dairy_budget(days=30, average_lactating_cows=20, liters_produced=12000,
                            liters_sold=10000, milk_price_per_liter=2, feed_cost=8000,
                            other_cost=2000, fixed_cost=1000, other_revenue=500)
        self.assertEqual(milk.liters_produced_per_cow_day, 20)
        self.assertEqual(milk.break_even_milk_price_per_liter, D("1.05"))
        lot = feedlot_budget(heads_placed=10, heads_sold=9, days=100, initial_weight_kg=400,
                             daily_gain_kg=1, carcass_yield_pct=54, purchase_price_per_head=3000,
                             feed_cost_per_head_day=12, other_cost_per_head_day=1, other_lot_cost=1000,
                             sale_price_per_arroba=300, sale_deduction_pct=2)
        self.assertEqual(lot.arrobas_sold, 162)
        self.assertEqual(lot.operating_result, 47628 - 44000)

    def test_futures_vs_put_with_excess_volume(self):
        r = hedge_scenario("CCM", "sell", 1100, 950, 850, 100, -30000, 65, 58, -3, 62, 2,
                           10, 12, 1000, 5, 500)
        self.assertEqual((r.contracts, r.excess_units), (2, 50))
        self.assertEqual(r.futures_result, 850*55 - 30000 + 900*7 - 20)
        self.assertEqual(r.option_result, 850*55 - 30000 + 900*2 - 24)
        self.assertEqual(r.futures_cash_shortfall, 2000 + 4500 + 20 - 500)
