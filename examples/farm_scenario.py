"""Compare three hypothetical selling prices with fixed production and costs."""
from agrofinbr import farm_budget

for price in (90, 120, 150):
    b = farm_budget(1000, price, 75, 20000)
    print(f"Price: R$ {price}/unit | Operating result: R$ {b.operating_result:,.2f} | Margin: {b.margin_pct:.2f}%")
