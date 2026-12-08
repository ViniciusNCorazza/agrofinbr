"""Fictional annual farm cash budget, no personal or real customer data."""
from agrofinbr import CashMonth, liquidity_stress

months = [CashMonth(24000 if i == 6 else 0, 1000, debt_service=500)
          for i in range(1, 13)]
for name, r in liquidity_stress(months, 3000, 1000).items():
    print(name)
    print("Cobertura simplificada:", r.coverage_ratio)
    print("Saldo final:", r.closing_cash)
    print("Pior saldo:", r.minimum_cash, "mês", r.minimum_cash_month)
    print("Caixa inicial necessário:", r.required_opening_cash)
    print("Meses abaixo da reserva:", r.months_below_reserve)
