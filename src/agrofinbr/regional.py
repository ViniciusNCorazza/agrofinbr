"""Annual regional benchmarks from selected official IBGE SIDRA tables.

Only public geographic codes and periods are sent to IBGE. Missing markers
remain missing; money is nominal BRL. Derived unit values are not quotations.
"""
from dataclasses import dataclass
from decimal import Decimal, localcontext
import re
import unicodedata
from .sidra import sidra
from .http import DataSourceError

D = Decimal
UF_CODES = frozenset("11 12 13 14 15 16 17 21 22 23 24 25 26 27 28 29 31 32 33 35 41 42 43 50 51 52 53".split())

# (table, classification, category, source variable, metric, expected unit, scale)
_CROPS = {
    "soybean": "2713",
    "corn": "2711",
}
REGIONAL_PRODUCTS = ("soybean", "corn", "cattle", "milk")
_CROP_METRICS = (
    ("216", "harvested_area_ha", "hectares", D(1), "ha"),
    ("214", "production_tonnes", "toneladas", D(1), "t"),
    ("215", "production_value_brl", "mil reais", D(1000), "BRL"),
)
_MILK_METRICS = (
    ("106", "production_litres", "mil litros", D(1000), "L"),
    ("215", "production_value_brl", "mil reais", D(1000), "BRL"),
)
_CATTLE_METRICS = (("105", "herd_heads", "cabecas", D(1), "head"),)


@dataclass(frozen=True)
class RegionalObservation:
    year: int
    metric: str
    value: Decimal | None
    unit: str
    raw_value: str
    source_unit: str
    variable_code: str


@dataclass(frozen=True)
class RegionalIndicator:
    metric: str
    unit: str
    previous_value: Decimal | None
    current_value: Decimal | None
    change_pct: Decimal | None


@dataclass(frozen=True)
class RegionalReport:
    product: str
    geography_code: str
    geography_name: str
    geography_level: str
    previous_year: int
    current_year: int
    source_table: int
    source_url: str
    observations: tuple[RegionalObservation, ...]
    indicators: tuple[RegionalIndicator, ...]


def _geography(code):
    if not isinstance(code, str) or not re.fullmatch(r"[0-9]{1,7}", code):
        raise ValueError("Use a public IBGE geography code: 1, a UF code, or a seven-digit municipality code.")
    if code == "1":
        return "n1/all", "Brazil"
    if code in UF_CODES:
        return "n3/" + code, "UF"
    if len(code) == 7 and code[:2] in UF_CODES:
        return "n6/" + code, "municipality"
    raise ValueError("Invalid IBGE geography code.")


def _normalized(s):
    return "".join(c for c in unicodedata.normalize("NFKD", s.casefold()) if not unicodedata.combining(c)).strip()


def _ratio(n, d, scale=D(1)):
    if n is None or d is None or d <= 0:
        return None
    return n * scale / d


def _change(old, new):
    if old is None or new is None or old <= 0:
        return None
    return (new - old) / old * 100


def regional_benchmark(product: str, geography_code: str, year: int, *, timeout: float = 30) -> RegionalReport:
    """Fetch the requested year and prior year for a single geography/product.

    Year is explicit (2001 onward); availability is determined by SIDRA.
    Unit, dimensions and completeness are checked, not inferred from row order.
    A missing source observation is preserved, while missing rows or duplicate
    dimensions cause an error. Municipality existence is checked by the source.
    """
    if not isinstance(product, str) or product not in REGIONAL_PRODUCTS:
        raise ValueError("Supported products: soybean, corn, cattle, milk.")
    geo, level = _geography(geography_code)
    if isinstance(year, bool) or not isinstance(year, int) or not 2001 <= year <= 2099:
        raise ValueError("Use an explicit reference year from 2001 to 2099.")
    if product in _CROPS:
        table, classification, category, metrics = 1612, "81", _CROPS[product], _CROP_METRICS
    elif product == "milk":
        table, classification, category, metrics = 74, "80", "2682", _MILK_METRICS
    else:
        table, classification, category, metrics = 3939, "79", "2670", _CATTLE_METRICS
    variables = {m[0]: m[1:] for m in metrics}
    years = (year - 1, year)
    path = (f"t/{table}/{geo}/v/{','.join(variables)}/p/{years[0]},{years[1]}"
            f"/c{classification}/{category}")
    data = sidra(path, timeout=timeout)
    observations = {}
    names = set()
    for row in data:
        fields = row.fields
        try:
            code, name = fields["D1C"], fields["D1N"]
            var, period, cat = fields["D2C"], fields["D3C"], fields["D4C"]
        except KeyError:
            raise DataSourceError("Regional source dimensions missing.") from None
        if (code != geography_code or not name.strip() or var not in variables
                or period not in {str(y) for y in years} or cat != category):
            raise DataSourceError("Regional source returned unexpected dimensions.")
        metric, expected, scale, unit = variables[var]
        if _normalized(row.unit) != expected:
            raise DataSourceError("Regional source unit changed; review SIDRA metadata.")
        key = (int(period), metric)
        if key in observations:
            raise DataSourceError("Duplicate regional observation.")
        if row.value is not None and (not row.value.is_finite() or row.value < 0):
            raise DataSourceError("Invalid regional observation.")
        names.add(name)
        with localcontext() as ctx:
            ctx.prec = 40
            value = row.value * scale if row.value is not None else None
        observations[key] = RegionalObservation(int(period), metric, value, unit,
                                               row.raw_value, row.unit, var)
    if len(observations) != len(metrics) * 2 or len(names) != 1:
        raise DataSourceError("Incomplete or inconsistent regional source response.")
    values = {y: {metric: observations[(y, metric)].value
                  for _, metric, _, _, _ in metrics} for y in years}
    units = {metric: unit for _, metric, _, _, unit in metrics}
    with localcontext() as ctx:
        ctx.prec = 40
        if product in _CROPS:
            units.update(yield_kg_per_ha="kg/ha", implied_value_brl_per_tonne="BRL/t",
                         production_value_brl_per_ha="BRL/ha")
            for v in values.values():
                v["yield_kg_per_ha"] = _ratio(v["production_tonnes"], v["harvested_area_ha"], D(1000))
                v["implied_value_brl_per_tonne"] = _ratio(v["production_value_brl"], v["production_tonnes"])
                v["production_value_brl_per_ha"] = _ratio(v["production_value_brl"], v["harvested_area_ha"])
        elif product == "milk":
            units["implied_value_brl_per_litre"] = "BRL/L"
            for v in values.values():
                v["implied_value_brl_per_litre"] = _ratio(v["production_value_brl"], v["production_litres"])
        indicators = tuple(RegionalIndicator(k, unit, values[years[0]][k], values[year][k],
                                            _change(values[years[0]][k], values[year][k]))
                           for k, unit in units.items())
    return RegionalReport(product, geography_code, next(iter(names)), level, *years,
                          table, "https://apisidra.ibge.gov.br/values/" + path,
                          tuple(observations[k] for k in sorted(observations)), indicators)
