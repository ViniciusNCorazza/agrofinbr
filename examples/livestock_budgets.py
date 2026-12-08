"""Fictional assumptions only; no private records or current price quotes."""
from agrofinbr import feedlot_budget, dairy_budget

beef = feedlot_budget(heads_placed=100, heads_sold=99, days=100,
    initial_weight_kg=360, daily_gain_kg="1.5", carcass_yield_pct=55,
    purchase_price_per_head=3000, feed_cost_per_head_day=12,
    other_cost_per_head_day=2, other_lot_cost=10000, sale_price_per_arroba=280,
    sale_deduction_pct=1, animal_days=9950)
print(f"Corte: {beef.arrobas_sold:.2f} @ de carcaça vendidas")
print(f"Resultado do lote: R$ {beef.operating_result:.2f}")
print(f"Preço bruto de equilíbrio: R$ {beef.break_even_gross_price_per_arroba:.2f}/@")

milk = dairy_budget(days=30, average_lactating_cows=50, liters_produced=30000,
    liters_sold=29000, milk_price_per_liter="2.50", feed_cost=30000,
    other_cost=12000, fixed_cost=15000, other_revenue=2000)
print(f"Leite: {milk.liters_produced_per_cow_day:.2f} L/vaca/dia")
print(f"Resultado do período: R$ {milk.operating_result:.2f}")
print(f"Preço de equilíbrio: R$ {milk.break_even_milk_price_per_liter:.2f}/L")
