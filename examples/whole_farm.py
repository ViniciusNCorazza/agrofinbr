"""Fictional property: grain internally supplied to dairy, no private data."""
from agrofinbr import Activity, CostLayers, InternalTransfer, consolidate_farm, BalanceSheet, financial_diagnosis

farm = consolidate_farm([
    Activity("graos", 240000, CostLayers(120000, 20000, 10000), 2),
    Activity("leite", 300000, CostLayers(180000, 30000, 20000), 3),
], transfers=[InternalTransfer("graos", "leite", 40000)],
   shared_costs=CostLayers(25000, 15000, 10000))
print("Receita externa:", farm.external_revenue, "CT:", farm.ct, "Lucro econômico:", farm.economic_profit)
diagnosis = financial_diagnosis(BalanceSheet(200000, 800000, 100000, 400000),
                                BalanceSheet(300000, 900000, 150000, 350000),
                                gross_revenue=540000, net_farm_income=100000,
                                interest_expense=30000, unpaid_labor_management=20000)
print("Liquidez corrente:", diagnosis.closing.current_ratio, "ROA:", diagnosis.return_on_assets_pct)
