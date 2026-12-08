"""Official public data; no farm or customer records."""
from agrofinbr import regional_benchmark

for product in ("soybean", "corn", "milk", "cattle"):
    r = regional_benchmark(product, "31", 2024)
    print(r.product, r.geography_name, r.current_year)
    for item in r.indicators:
        print(item.metric, item.current_value, item.unit, item.change_pct)
    print(r.source_url)
