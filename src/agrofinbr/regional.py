"""Annual regional benchmarks from selected official IBGE SIDRA tables.

Only public geographic codes and periods are sent to IBGE. Missing markers
remain missing; money is nominal BRL. Derived unit values are not quotations.
"""
import csv
from io import StringIO
from html import escape
from dataclasses import dataclass
from decimal import Decimal, ROUND_HALF_UP, localcontext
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
    "wheat": "2716",
    "rice": "2692",
    "beans": "2702",
    "sorghum": "2714",
    "cassava": "2708",
    "sugarcane": "2696",
    "cotton": "2689",
    "castor": "2707",
    "pumpkin": "83374",
    "hay_alfalfa": "40471",
    "lettuce": "83375",
    "garlic": "2690",
    "peanut": "2691",
    "oats": "2693",
    "sweet_potato": "2694",
    "potato": "2695",
    "forage_cane": "40470",
    "canola": "83384",
    "onion": "2697",
    "carrot": "83381",
    "rye": "2698",
    "barley": "2699",
    "chayote": "83379",
    "pea": "2700",
    "fava_bean": "2701",
    "tobacco": "2703",
    "sesame": "83383",
    "sunflower": "109179",
    "yam": "83382",
    "jute": "2704",
    "linseed": "2705",
    "malva": "2706",
    "watermelon": "2709",
    "melon": "2710",
    "green_corn": "83377",
    "strawberry": "83378",
    "bell_pepper": "83376",
    "ramie": "2712",
    "cabbage": "83380",
    "tomato": "2715",
    "triticale": "109180",
}
# SIDRA 1613 notes 2 and 4 override the generic "Toneladas" label. Never join
# thousands of individual fruit or bunches to tonnes, or coffee cherries to beans.
# Keep the existing 2002-based vectors for later introductions (with "..." gaps).
_PERENNIAL_FIRST = {
    **dict.fromkeys("2718 2719 2722 2726 2740 2743 2744 2746 2748".split(), 1974),
    **dict.fromkeys("2721 2729 2732 90001".split(), 1981),
    **dict.fromkeys("2725 2728 2747".split(), 1988),
    **dict.fromkeys("2717 2720 2724 2730 2731 2733 2734 2735 2736 2737 2738 2739 2741 2742 2745".split(), 2001),
    **dict.fromkeys("2723 31619 31620 45981 83385 83386 83387".split(), 2002),
}

_PERENNIALS = {
    "coffee": "2723",
    "arabica": "31619",
    "canephora": "31620",
    "cocoa": "2722",
    "orange": "2733",
    "banana": "2720",
    "grape": "2748",
    "apple": "2735",
    "acai": "45981",
    "mango": "2737",
    "lemon": "2734",
    "papaya": "2736",
    "avocado": "2717",
    "tree_cotton": "2718",
    "acerola": "83385",
    "olive": "2719",
    "rubber": "2721",
    "persimmon": "2724",
    "cashew_nut": "2725",
    "tea": "2726",
    "cupuacu": "83386",
    "oil_palm": "2728",
    "yerba_mate": "2729",
    "fig": "2730",
    "guava": "2731",
    "soursop": "83387",
    "guarana": "2732",
    "passion_fruit": "2738",
    "quince": "2739",
    "walnut": "2740",
    "palm_heart": "90001",
    "pear": "2741",
    "peach": "2742",
    "black_pepper": "2743",
    "sisal": "2744",
    "tangerine": "2745",
    "tung": "2746",
    "annatto": "2747",
}
REGIONAL_PRODUCTS = (*_CROPS, *_PERENNIALS, "cattle", "milk")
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


def _ratio_indicator(old, new, metric, unit, numerator, denominator, scale=D(1)):
    previous = _ratio(old[numerator], old[denominator], scale)
    current = _ratio(new[numerator], new[denominator], scale)
    change = None
    if previous is not None and current is not None:
        # Compute growth from the observations. The unit scale cancels,
        # and rounded recurring quotients can otherwise shift half-cent ties.
        with localcontext() as ctx:
            ctx.prec *= 2
            base = old[numerator] * new[denominator]
            latest = new[numerator] * old[denominator]
        change = _change(base, latest)
    return RegionalIndicator(metric, unit, previous, current, change)


def _first_crop_year(product: str) -> int:
    """Earliest prior year reviewed for two-year comparisons, by PAM product."""
    if product in _CROPS:
        # PAM 1612 note 2. Before 2001 the source used thousands of fruits.
        return 2001 if product in ("watermelon", "melon") else 2000
    first = _PERENNIAL_FIRST[_PERENNIALS[product]]
    # 2002 is only a storage offset for later series. Keep their reviewed
    # window, including gaps before a new category appears.
    return 2012 if first == 2002 and product != "coffee" else max(2000, first)


def regional_benchmark(product: str, geography_code: str, year: int, *, timeout: float = 30) -> RegionalReport:
    """Fetch the requested year and prior year for a single geography/product.

    Year is explicit (2001 onward); availability is determined by SIDRA.
    Unit, dimensions and completeness are checked, not inferred from row order.
    A missing source observation is preserved, while missing rows or duplicate
    dimensions cause an error. Municipality existence is checked by the source.
    """
    if not isinstance(product, str) or product not in REGIONAL_PRODUCTS:
        raise ValueError("Supported products: " + ", ".join(REGIONAL_PRODUCTS) + ".")
    geo, level = _geography(geography_code)
    if isinstance(year, bool) or not isinstance(year, int) or not 2001 <= year <= 2099:
        raise ValueError("Use an explicit reference year from 2001 to 2099.")
    if product in _CROPS or product in _PERENNIALS:
        start = _first_crop_year(product)
        if year <= start:
            raise ValueError(f"For {product} compare annual pairs starting with {start}/{start + 1}.")
    if product in _CROPS:
        table, classification, category, metrics = 1612, "81", _CROPS[product], _CROP_METRICS
    elif product in _PERENNIALS:
        table, classification, category, metrics = 1613, "82", _PERENNIALS[product], _CROP_METRICS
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
        if row.value is None and row.raw_value not in {"...", "..", "-", "X"}:
            raise DataSourceError("Unknown regional source marker.")
        if row.value is not None and (not row.value.is_finite() or not 0 <= row.value <= D('1e24')):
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
    old, new = values[years[0]], values[year]
    with localcontext() as ctx:
        ctx.prec = 40
        indicators = tuple(RegionalIndicator(k, unit, old[k], new[k], _change(old[k], new[k]))
                           for _, k, _, _, unit in metrics)
        if metrics is _CROP_METRICS:
            indicators += (
                _ratio_indicator(old, new, "yield_kg_per_ha", "kg/ha",
                                 "production_tonnes", "harvested_area_ha", D(1000)),
                _ratio_indicator(old, new, "implied_value_brl_per_tonne", "BRL/t",
                                 "production_value_brl", "production_tonnes"),
                _ratio_indicator(old, new, "production_value_brl_per_ha", "BRL/ha",
                                 "production_value_brl", "harvested_area_ha"),
            )
        elif product == "milk":
            indicators += (_ratio_indicator(old, new, "implied_value_brl_per_litre", "BRL/L",
                                            "production_value_brl", "production_litres"),)
    return RegionalReport(product, geography_code, next(iter(names)), level, *years,
                          table, "https://apisidra.ibge.gov.br/values/" + path,
                          tuple(observations[k] for k in sorted(observations)), indicators)


def _csv_text(value: str) -> str:
    # A provider's text is not executable spreadsheet content. Keep labels
    # available, but neutralize formula prefixes and control characters.
    value = str(value).replace("\r", " ").replace("\n", " ").replace("\t", " ")
    if value.lstrip().startswith(("=", "+", "-", "@")):
        return "'" + value
    return value


def regional_csv(report: RegionalReport) -> str:
    """Export annual comparisons with fixed columns, decimal dots and provenance."""
    output = StringIO(newline="")
    writer = csv.writer(output, lineterminator="\n")
    writer.writerow(("product", "geography_code", "geography_name", "source_table",
                     "source_url", "metric", "unit", "previous_year", "previous_value",
                     "current_year", "current_value", "change_pct"))
    for item in report.indicators:
        writer.writerow((_csv_text(report.product), _csv_text(report.geography_code),
                         _csv_text(report.geography_name), report.source_table,
                         _csv_text(report.source_url), _csv_text(item.metric), _csv_text(item.unit),
                         report.previous_year, item.previous_value,
                         report.current_year, item.current_value, item.change_pct))
    return output.getvalue()


_LABELS = {
    "harvested_area_ha": "Área colhida",
    "production_tonnes": "Quantidade produzida",
    "production_value_brl": "Valor nominal da produção",
    "yield_kg_per_ha": "Rendimento derivado",
    "implied_value_brl_per_tonne": "Valor implícito por tonelada",
    "production_value_brl_per_ha": "Valor da produção por hectare",
    "herd_heads": "Efetivo bovino",
    "production_litres": "Produção de leite",
    "implied_value_brl_per_litre": "Valor implícito por litro",
}
_PRODUCTS = {
    "acai": "Açaí",
    "acerola": "Acerola",
    "annatto": "Urucum (semente)",
    "apple": "Maçã",
    "arabica": "Café em grão · arábica",
    "avocado": "Abacate",
    "banana": "Banana em cacho",
    "barley": "Cevada (em grão)",
    "beans": "Feijão (em grão)",
    "bell_pepper": "Pimentão",
    "black_pepper": "Pimenta-do-reino",
    "cabbage": "Repolho",
    "canephora": "Café em grão · canephora",
    "canola": "Canola",
    "carrot": "Cenoura",
    "cashew_nut": "Castanha de caju",
    "cassava": "Mandioca",
    "castor": "Mamona (baga)",
    "cattle": "Bovinos",
    "chayote": "Chuchu",
    "cocoa": "Cacau em amêndoa",
    "coffee": "Café em grão · total",
    "corn": "Milho",
    "cotton": "Algodão herbáceo (em caroço)",
    "cupuacu": "Cupuaçu",
    "fava_bean": "Fava (em grão)",
    "fig": "Figo",
    "forage_cane": "Cana para forragem",
    "garlic": "Alho",
    "grape": "Uva",
    "green_corn": "Milho verde",
    "guarana": "Guaraná (semente)",
    "guava": "Goiaba",
    "hay_alfalfa": "Alfafa fenada",
    "jute": "Juta (fibra)",
    "lemon": "Limão",
    "lettuce": "Alface",
    "linseed": "Linho (semente)",
    "malva": "Malva (fibra)",
    "watermelon": "Melancia",
    "melon": "Melão",
    "mango": "Manga",
    "milk": "Leite",
    "oats": "Aveia (em grão)",
    "oil_palm": "Dendê (cacho de coco)",
    "olive": "Azeitona",
    "onion": "Cebola",
    "orange": "Laranja",
    "palm_heart": "Palmito",
    "papaya": "Mamão",
    "passion_fruit": "Maracujá",
    "pea": "Ervilha (em grão)",
    "peach": "Pêssego",
    "peanut": "Amendoim (em casca)",
    "pear": "Pera",
    "persimmon": "Caqui",
    "potato": "Batata-inglesa",
    "pumpkin": "Abóbora",
    "quince": "Marmelo",
    "ramie": "Rami (fibra)",
    "rice": "Arroz (em casca)",
    "rubber": "Borracha (látex coagulado)",
    "rye": "Centeio (em grão)",
    "sesame": "Gergelim",
    "sisal": "Sisal ou agave (fibra)",
    "sorghum": "Sorgo (em grão)",
    "soursop": "Graviola",
    "soybean": "Soja",
    "strawberry": "Morango",
    "sugarcane": "Cana-de-açúcar",
    "sunflower": "Girassol (em grão)",
    "sweet_potato": "Batata-doce",
    "tangerine": "Tangerina",
    "tea": "Chá-da-índia (folha verde)",
    "tobacco": "Fumo (em folha)",
    "tomato": "Tomate",
    "tree_cotton": "Algodão arbóreo (em caroço)",
    "triticale": "Triticale (em grão)",
    "tung": "Tungue (fruto seco)",
    "walnut": "Noz (fruto seco)",
    "wheat": "Trigo (em grão)",
    "yam": "Inhame",
    "yerba_mate": "Erva-mate (folha verde)"
}


def _display(value):
    if value is None:
        return "—"
    # Format only ordinary, bounded output; preserve exact values in CSV/JSON.
    if not isinstance(value, D) or not value.is_finite():
        raise ValueError("Expected a finite Decimal indicator.")
    if value == 0:
        value = D(0)
    with localcontext() as ctx:
        ctx.rounding = ROUND_HALF_UP
        if value.copy_abs() > D("1e30"):
            return format(value, ".4E")
        out = f"{value:,.2f}".translate(str.maketrans(",.", ".,"))
    return "0,00" if out == "-0,00" else out


def regional_html(report: RegionalReport) -> str:
    """Self-contained static HTML with escaped source text and no network resources."""
    title = escape(_PRODUCTS.get(report.product, report.product))
    name = escape(report.geography_name)
    rows = []
    for item in report.indicators:
        label = escape(_LABELS.get(item.metric, item.metric))
        unit = escape(item.unit)
        rows.append(f'<tr><th scope="row">{label}</th><td>{unit}</td>'
                    f'<td>{_display(item.previous_value)}</td><td>{_display(item.current_value)}</td>'
                    f'<td>{_display(item.change_pct)}</td></tr>')
    source_rows = []
    for item in report.observations:
        source_rows.append(f'<tr><td>{item.year}</td><th scope="row">{escape(item.metric)}</th>'
                           f'<td>{escape(item.variable_code)}</td><td>{escape(item.raw_value)}</td>'
                           f'<td>{escape(item.source_unit)}</td></tr>')
    return f'''<!doctype html>
<html lang="pt-BR"><head><meta charset="utf-8">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; script-src 'none'; style-src 'unsafe-inline'; connect-src 'none'; object-src 'none'; base-uri 'none'; form-action 'none'">
<meta name="referrer" content="no-referrer"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>AgroFinBR | {title} — {name}</title>
<style>
*{{box-sizing:border-box}}body{{margin:0;background:#f3f6f2;color:#20382c;font:16px/1.5 system-ui,sans-serif}}main{{max-width:1050px;margin:auto;padding:28px 20px}}h1{{font-size:clamp(1.6rem,4vw,2.4rem);line-height:1.2;margin:8px 0}}h2{{font-size:1.25rem}}p{{margin:8px 0 14px}}section{{background:white;border:1px solid #dbe4dc;border-radius:12px;padding:18px;margin:16px 0}}.muted{{color:#52665a;font-size:.9rem}}.scroll{{overflow-x:auto}}table{{width:100%;border-collapse:collapse;font-variant-numeric:tabular-nums}}th,td{{padding:10px;border-bottom:1px solid #dbe4dc;text-align:right;white-space:nowrap}}th:first-child{{text-align:left}}thead{{background:#edf3ed}}code{{overflow-wrap:anywhere;white-space:normal}}@media print{{body{{background:white}}main{{padding:0}}section{{border:none;break-inside:avoid}}.scroll{{overflow:visible}}th,td{{white-space:normal;font-size:10px;padding:5px}}}}
</style></head><body><main>
<header><p class="muted">AgroFinBR · Relatório regional · Fonte: IBGE / SIDRA</p>
<h1>{title} — {name}</h1><p>Comparação anual: {report.previous_year} e {report.current_year} · Código territorial: {escape(report.geography_code)}</p></header>
<section><h2>Indicadores econômicos e produtivos</h2><div class="scroll"><table>
<thead><tr><th scope="col">Indicador</th><th scope="col">Unidade</th><th scope="col">{report.previous_year}</th><th scope="col">{report.current_year}</th><th scope="col">Variação (%)</th></tr></thead>
<tbody>{''.join(rows)}</tbody></table></div>
<p class="muted">Valores monetários nominais. A variação é indefinida quando o ano anterior é zero ou uma observação está ausente. "—" indica valor não disponível ou cálculo indefinido. Valores implícitos são razões entre agregados anuais, não cotações de mercado, lucro ou custo.</p></section>
<section><h2>Observações originais e proveniência</h2><p>Tabela SIDRA {report.source_table}. Consulta reproduzível:</p><p><code>{escape(report.source_url)}</code></p>
<div class="scroll"><table><thead><tr><th scope="col">Ano</th><th scope="col">Métrica</th><th scope="col">Variável</th><th scope="col">Valor original</th><th scope="col">Unidade original</th></tr></thead>
<tbody>{''.join(source_rows)}</tbody></table></div><p class="muted">Dados sujeitos a revisão pelo IBGE. O HTML arredonda os indicadores para apresentação; JSON e CSV preservam a precisão do cálculo. Nenhum script ou recurso remoto é usado.</p></section>
</main></body></html>
'''
