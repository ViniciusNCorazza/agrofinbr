"""Compare hypothetical rural investments over the same five annual periods."""
from agrofinbr import compare_investments, financing_schedule

projects = {
    "Melhoria de pastagem": [-100000, 28000, 30000, 32000, 34000, 36000],
    "Sistema de irrigação": [-100000, 22000, 28000, 35000, 40000, 45000],
}
for name, result in compare_investments(projects, 12).items():
    print(name, "VPL:", round(result.net_present_value, 2),
          "TIR (% a.a.):", round(result.internal_rate_of_return_pct, 2),
          "Payback (anos):", round(result.simple_payback_periods, 2))

for method in ("PRICE", "SAC"):
    loan = financing_schedule(60000, "1.0", 24, method)
    print(method, "Juros:", round(loan.total_interest, 2),
          "Total:", round(loan.total_paid, 2))
