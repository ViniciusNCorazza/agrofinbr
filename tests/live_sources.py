"""Opt-in integration smoke check; no credentials or private data required."""
from decimal import Decimal
from agrofinbr import rural_credit_year, sidra

report = rural_credit_year(2024, timeout=25)
assert len(report.months) == 12
assert report.total_originations_brl_million > 0
assert report.year_end_balance_brl_million > 0
print("BCB: two complete credit series returned valid positive aggregates.")
rows = sidra("t/1612/n1/all/v/all/p/2024/c81/all", timeout=25)
assert rows and any(isinstance(row.value, Decimal) and row.unit for row in rows)
print("IBGE: PAM table returned numeric observations with source units.")

from agrofinbr import regional_benchmark, regional_csv, regional_html
for product in ("soybean", "corn", "cattle", "milk"):
    regional = regional_benchmark(product, "31", 2024, timeout=25)
    assert regional.geography_code == "31" and regional.geography_name
    assert all(i.current_value is not None and i.current_value > 0 for i in regional.indicators)
    assert regional_csv(regional).count("\n") == len(regional.indicators) + 1
    assert "script-src 'none'" in regional_html(regional)
    print(f"IBGE regional {product}: {regional.geography_name} {regional.current_year};")
    for item in regional.indicators:
        print(f"  {item.metric}: {item.current_value} {item.unit}")
municipal = regional_benchmark("milk", "3170206", 2024, timeout=25)
assert municipal.geography_level == "municipality" and municipal.geography_name
assert any(i.current_value is not None and i.current_value > 0 for i in municipal.indicators)
print("IBGE municipal milk: public municipality code and units validated.")
