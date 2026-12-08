"""Fictional examples, no downloads or personal information."""
from agrofinbr import (SuccessionShare, succession_scenario, Triangular,
                       RiskAssumptions, PortfolioActivity, simulate_portfolio_risk)

def constant(x):
    return Triangular(x, x, x)

crop = RiskAssumptions(Triangular(800, 1000, 1200), Triangular(90, 120, 150),
                       constant(75), constant(20000), -.3)
livestock = RiskAssumptions(Triangular(350, 400, 450), Triangular(240, 270, 300),
                            constant(185), constant(18000))
risk = simulate_portfolio_risk([
    PortfolioActivity("crop", crop, .6),
    PortfolioActivity("livestock", livestock, .3),
], shared_cost=Triangular(4000, 5000, 6000), samples=10000, seed=42)
print("Joint result:", risk.summary)
print("Simulated frequency below target:", risk.fraction_below_target)

continuity = succession_scenario(100000, 900000, 200000, debt_due_now=100000,
                                 transfer_costs=50000, minimum_reserve=20000,
                                 shares=[SuccessionShare("A", 5000, 10000),
                                         SuccessionShare("B", 5000, 0)])
print("Cash shortfall:", continuity.reserve_shortfall)
