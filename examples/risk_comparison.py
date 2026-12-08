"""Synthetic scenario comparison; no real prices or records."""
from dataclasses import replace
from agrofinbr import Triangular, RiskAssumptions, compare_risks

a = RiskAssumptions(Triangular(800, 1000, 1200), Triangular(90, 120, 150),
                    Triangular(65, 75, 95), Triangular(18000, 20000, 24000), -.3)
b = replace(a, quantity=Triangular(850, 1100, 1300), fixed_cost=Triangular(23000, 25000, 28000))
r = compare_risks(a, b, samples=10000, seed=42)
for name, result in (("A", r.project_a), ("B", r.project_b)):
    s = result.summary
    print(name, "média", round(s.mean, 2), "P5", round(s.p05, 2),
          "fração negativa (%)", round(100*s.fraction_negative, 2))
print("Diferença B-A, P5:", round(r.difference_b_minus_a.p05, 2))
print("Fração B>A (%):", round(100*r.difference_b_minus_a.fraction_positive, 2))
