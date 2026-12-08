"""Fictional cost layers and incremental decision, no real farm records."""
from agrofinbr import economic_budget, partial_budget, straight_line_depreciation, capital_opportunity_cost

report = economic_budget(100000, 70000,
                         depreciation=straight_line_depreciation(200000, 20000, 10),
                         management_remuneration=12000,
                         own_fixed_capital_opportunity=capital_opportunity_cost(300000, 6),
                         land_opportunity=10000)
print("COE:", report.coe, "COT:", report.cot, "CT:", report.ct)
print("Margem bruta:", report.gross_margin, "Lucro econômico:", report.economic_profit)
print("Resultado incremental:", partial_budget(20000, 10000, 18000, 5000).incremental_result)
