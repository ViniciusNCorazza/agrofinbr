"""Local Conab cost-reference parsing, filtering, and compatible producer-price comparison.

No network access, no data fabrication, and no automatic conversion between
Conab reference cost layers and farm COE/COT/CT or cash flow.
"""
from collections.abc import Sequence
from dataclasses import dataclass
from decimal import Decimal, InvalidOperation, localcontext
import json
import re
import unicodedata

from .finance import _d
from .market import _date, _today, summarize_market
from .project import _local_text
from .regional import _csv_text

D = Decimal
MAX_COST_REPORT_BYTES = 16 * 1024 * 1024
MAX_SELECTED_COST_BYTES = 32 * 1024
MAX_WORKSHEETS = 5000

COST_PRODUCTS: dict[str, str] = {
    "soja": "Soja",
    "milho1": "Milho · arquivo 1ª safra",
    "milho2": "Milho · arquivo 2ª safra",
    "arabica": "Café arábica",
    "conilon": "Café conilon",
    "trigo": "Trigo",
    "sorgo": "Sorgo",
    "aveia": "Aveia",
    "cevada": "Cevada",
    "canola": "Canola",
    "girassol": "Girassol",
    "mamona": "Mamona",
    "frango": "Avicultura",
}

COST_MARKET_MAP: dict[str, str] = {
    "soja": "soja",
    "milho1": "milho",
    "milho2": "milho",
    "arabica": "cafe",
    "conilon": "cafe_robusta",
    "trigo": "trigo",
    "sorgo": "sorgo",
    "aveia": "aveia",
}

COST_LAYERS = ("variavel", "operacional", "total")
COST_UFS = frozenset(
    "AC AL AP AM BA CE DF ES GO MA MG MS MT PA PB PE PI PR RJ RN RO RR RS SC SE SP TO".split()
)
ELIGIBLE_PRICE_SOURCES = frozenset(("conab_siagro", "cepea", "deral", "conab_painel", "local"))

_SOURCE_URL_RE = re.compile(
    r"^https://www\.gov\.br/conab/pt-br/atuacao/informacoes-agropecuarias/"
    r"custos-de-producao/arquivos-custo-de-producao/"
    r"[A-Za-z0-9_.%/-]+/@@download(?:/file)?$"
)
_SHA256_RE = re.compile(r"^[a-f0-9]{64}$")
_MONTH_RE = re.compile(r"^(?:199\d|20\d{2})-(?:0[1-9]|1[0-2])$")
_CELL_RE = re.compile(r"^[A-Z]{1,3}[1-9]\d{0,6}$")
_DECIMAL_TEXT_RE = re.compile(r"^(?:\d+(?:\.\d*)?|\.\d+)(?:[eE][+-]?\d{1,3})?$")
_CONTROL_RE = re.compile(r"[\x00-\x1f\x7f]")
_HARVEST_YEAR_RE = re.compile(r"\b(?:19|20)\d{2}(?:/\d{2,4})?\b")
_MAX_COST_VALUE = D("1000000000")
_MAX_YIELD_VALUE = D("1000000")
_MAX_AREA_VALUE = D("1000000")
_MAX_PRICE_VALUE = D("100000000")
_VALID_STATUSES = frozenset(("index", "review", "accepted_local"))
_VALID_BASES = frozenset(("explicit_per_hectare", "per_hectare_verified_by_cost_reconciliation"))


@dataclass(frozen=True)
class CostLayerReference:
    brl_ha: Decimal
    brl_sc60kg: Decimal
    brl_ha_raw: str
    brl_sc60kg_raw: str
    cell_brl_ha: str
    cell_brl_sc60kg: str


@dataclass(frozen=True)
class ConabCostReference:
    key: str
    source_group: str
    source_url: str
    source_sha256: str
    sheet: str
    municipality: str
    uf: str
    harvest: str
    reference_month: str
    productivity_kg_ha: Decimal
    productivity_kg_ha_raw: str
    technical_description: tuple[str, ...]
    crop_description: tuple[str, ...]
    calculation_basis: tuple[str, ...]
    report_type: tuple[str, ...]
    cultivation_stage: str | None
    productivity_basis: str
    variavel: CostLayerReference
    operacional: CostLayerReference
    total: CostLayerReference


@dataclass(frozen=True)
class CostReportSummary:
    source: str
    source_url: str
    source_sha256: str
    worksheets: int
    accepted: tuple[ConabCostReference, ...]
    review_count: int
    index_count: int


@dataclass(frozen=True)
class CompatiblePriceMatch:
    product: str
    market: str
    unit: str
    kind: str
    frequency: str
    source: str
    date: str
    month: str
    price: Decimal


@dataclass(frozen=True)
class CostPriceComparison:
    reference: ConabCostReference
    price_match: CompatiblePriceMatch
    spread_over_variavel: Decimal
    spread_over_operacional: Decimal
    spread_over_total: Decimal
    price_to_variavel_pct: Decimal | None
    price_to_operacional_pct: Decimal | None
    price_to_total_pct: Decimal | None
    coverage_band: str


@dataclass(frozen=True)
class ReferenceCostScenario:
    reference: ConabCostReference
    area_ha: Decimal
    expected_price_brl_sc60kg: Decimal
    quantity_sc60kg: Decimal
    revenue: Decimal
    variable_cost: Decimal
    operating_cost: Decimal
    total_cost: Decimal
    result_over_variable: Decimal
    result_over_operating: Decimal
    result_over_total: Decimal
    break_even_price_brl_sc60kg: Decimal
    break_even_yield_sc60kg_ha: Decimal | None


def _norm_text(value: str) -> str:
    stripped = "".join(
        ch for ch in unicodedata.normalize("NFD", str(value))
        if not unicodedata.combining(ch)
    )
    return " ".join(stripped.strip().lower().split())


def _clean_text(value, maximum: int = 300, label: str = "cost report field") -> str:
    if not isinstance(value, str) or not 1 <= len(value) <= maximum or _CONTROL_RE.search(value):
        raise ValueError(f"Invalid {label}.")
    return value


def _text_tuple(values, label: str, *, require_nonempty: bool = True) -> tuple[str, ...]:
    if not isinstance(values, list) or len(values) > 30:
        raise ValueError(f"Invalid {label}.")
    items = tuple(_clean_text(v, 600, label) for v in values)
    if require_nonempty and not items:
        raise ValueError(f"Empty {label}.")
    return items


def _cost_decimal(value, maximum: Decimal = _MAX_COST_VALUE, *, positive: bool = False) -> tuple[Decimal, str]:
    if not isinstance(value, str) or len(value) > 50 or not _DECIMAL_TEXT_RE.fullmatch(value):
        raise ValueError("Invalid cost report decimal string.")
    try:
        parsed = D(value)
    except InvalidOperation as exc:
        raise ValueError("Invalid cost report decimal string.") from exc
    if not parsed.is_finite() or parsed < 0 or parsed > maximum or (positive and parsed <= 0):
        raise ValueError("Cost report numeric value out of supported bounds.")
    return parsed, value


def _cell_ref(value) -> str:
    if not isinstance(value, str) or not _CELL_RE.fullmatch(value):
        raise ValueError("Invalid worksheet cell reference.")
    return value


def _source_url(value) -> str:
    text = _clean_text(value, 500, "source URL")
    if ".." in text or not _SOURCE_URL_RE.fullmatch(text):
        raise ValueError("Unsupported Conab cost source URL.")
    return text


def _month_str(value, cutoff_month: str | None = None) -> str:
    if not isinstance(value, str) or not _MONTH_RE.fullmatch(value):
        raise ValueError("Invalid reference month.")
    if cutoff_month is not None and value > cutoff_month:
        raise ValueError("Future reference month is not permitted.")
    return value


def _reject_non_finite_constant(token: str):
    raise ValueError(f"Non-finite JSON constant not allowed: {token}.")


def _bounded_input(value, maximum: Decimal, label: str, *, allow_zero: bool = False) -> Decimal:
    if isinstance(value, bool):
        raise ValueError(f"{label} must not be boolean.")
    v = _d(value)
    if v > maximum or (v < 0 if allow_zero else v <= 0):
        raise ValueError(f"{label} is outside supported bounds.")
    return v


def _validate_exact_int(value, label: str) -> int:
    if type(value) is not int:
        raise ValueError(f"Expected integer {label}.")
    return value


def parse_cost_report(text: str, *, as_of=None) -> CostReportSummary:
    """Parse and strictly verify a local Conab cost report generated by normalize_conab_costs.py."""
    if not isinstance(text, str):
        raise ValueError("Cost report text must be a string.")
    if len(text.encode("utf-8")) > MAX_COST_REPORT_BYTES:
        raise ValueError("Cost report exceeds 16 MiB limit.")
    cutoff = (_today() if as_of is None else _date(as_of)).isoformat()[:7]
    try:
        data = json.loads(text.removeprefix("\ufeff"), parse_constant=_reject_non_finite_constant)
    except ValueError:
        raise ValueError("Invalid Conab cost report JSON.") from None
    if not isinstance(data, dict):
        raise ValueError("Cost report root must be a JSON object.")

    audit = data.get("audit")
    rows = data.get("sheets")
    if not isinstance(audit, dict) or not isinstance(rows, list) or not 1 <= len(rows) <= MAX_WORKSHEETS:
        raise ValueError("Cost report must contain audit metadata and 1 to 5000 worksheets.")
    worksheets = _validate_exact_int(audit.get("worksheets"), "worksheets count")
    if worksheets != len(rows):
        raise ValueError("Worksheet count mismatch in cost report audit.")

    source = audit.get("source")
    if not isinstance(source, str) or source not in COST_PRODUCTS:
        raise ValueError("Unknown Conab cost source group.")
    sha = audit.get("sha256")
    if not isinstance(sha, str) or not _SHA256_RE.fullmatch(sha):
        raise ValueError("Invalid Conab workbook SHA-256 hash.")
    source_url = _source_url(audit.get("url"))

    seen_sheets: set[str] = set()
    accepted: list[ConabCostReference] = []
    counts = {"index": 0, "review": 0, "accepted_local": 0}

    with localcontext() as ctx:
        ctx.prec = 40
        for row in rows:
            if not isinstance(row, dict):
                raise ValueError("Worksheet entry must be a JSON object.")
            status = row.get("status")
            if not isinstance(status, str) or status not in _VALID_STATUSES:
                raise ValueError("Unknown worksheet status in cost report.")
            counts[status] += 1
            sheet = _clean_text(row.get("sheet"), 150, "sheet name")
            if sheet in seen_sheets:
                raise ValueError("Duplicate worksheet name in cost report.")
            seen_sheets.add(sheet)
            if status != "accepted_local":
                continue

            if (
                row.get("source_group") != source
                or row.get("source_url") != source_url
                or row.get("source_sha256") != sha
            ):
                raise ValueError("Accepted worksheet provenance does not match report audit.")

            municipality = _clean_text(row.get("municipality"), 150, "municipality")
            uf = row.get("uf")
            if not isinstance(uf, str) or uf not in COST_UFS:
                raise ValueError("Invalid UF in accepted cost worksheet.")
            harvest = _clean_text(row.get("harvest"), 150, "harvest")
            ref_month = _month_str(row.get("reference_month"), cutoff)
            productivity, productivity_raw = _cost_decimal(
                row.get("productivity_kg_ha"), _MAX_YIELD_VALUE, positive=True
            )
            technical = _text_tuple(row.get("technical_description"), "technical description")
            crop = _text_tuple(row.get("crop_description"), "crop description")
            basis = _text_tuple(row.get("calculation_basis"), "calculation basis", require_nonempty=False)
            report = _text_tuple(row.get("report_type"), "report type")

            raw_stage = row.get("cultivation_stage")
            stage = None if raw_stage is None else _clean_text(raw_stage, 150, "cultivation stage")
            if source in ("arabica", "conilon") and stage is None:
                raise ValueError("Coffee cost reference requires an explicit cultivation stage.")

            prod_basis = row.get("productivity_basis")
            if not isinstance(prod_basis, str) or prod_basis not in _VALID_BASES:
                raise ValueError("Invalid productivity basis.")

            raw_costs = row.get("costs")
            if not isinstance(raw_costs, dict):
                raise ValueError("Missing cost layers in accepted worksheet.")

            sacks = productivity / D(60)
            tolerance = D("0.02") + D("0.01") / sacks
            layers: dict[str, CostLayerReference] = {}
            for layer_name in COST_LAYERS:
                layer = raw_costs.get(layer_name)
                if not isinstance(layer, dict) or not isinstance(layer.get("cells"), dict):
                    raise ValueError(f"Missing {layer_name} cost layer or cell provenance.")
                brl_ha, brl_ha_raw = _cost_decimal(layer.get("brl_ha"))
                brl_sc, brl_sc_raw = _cost_decimal(layer.get("brl_sc60kg"))
                cell_ha = _cell_ref(layer["cells"].get("brl_ha"))
                cell_sc = _cell_ref(layer["cells"].get("brl_sc60kg"))
                if abs(brl_ha / sacks - brl_sc) > tolerance:
                    raise ValueError(f"Cost layer {layer_name} is incompatible with declared productivity.")
                layers[layer_name] = CostLayerReference(
                    brl_ha=brl_ha,
                    brl_sc60kg=brl_sc,
                    brl_ha_raw=brl_ha_raw,
                    brl_sc60kg_raw=brl_sc_raw,
                    cell_brl_ha=cell_ha,
                    cell_brl_sc60kg=cell_sc,
                )

            for attr in ("brl_ha", "brl_sc60kg"):
                v_amt = getattr(layers["variavel"], attr)
                o_amt = getattr(layers["operacional"], attr)
                t_amt = getattr(layers["total"], attr)
                if not (0 <= v_amt <= o_amt <= t_amt and t_amt > 0):
                    raise ValueError("Invalid Conab cost layer ordering.")

            accepted.append(
                ConabCostReference(
                    key=f"{sha}/{sheet}",
                    source_group=source,
                    source_url=source_url,
                    source_sha256=sha,
                    sheet=sheet,
                    municipality=municipality,
                    uf=uf,
                    harvest=harvest,
                    reference_month=ref_month,
                    productivity_kg_ha=productivity,
                    productivity_kg_ha_raw=productivity_raw,
                    technical_description=technical,
                    crop_description=crop,
                    calculation_basis=basis,
                    report_type=report,
                    cultivation_stage=stage,
                    productivity_basis=prod_basis,
                    variavel=layers["variavel"],
                    operacional=layers["operacional"],
                    total=layers["total"],
                )
            )

    declared_counts = audit.get("counts")
    if not isinstance(declared_counts, dict):
        raise ValueError("Missing worksheet counts in cost report audit.")
    for status_name, actual_count in counts.items():
        declared = declared_counts.get(status_name, 0)
        if _validate_exact_int(declared, f"declared {status_name} count") != actual_count:
            raise ValueError("Inconsistent worksheet disposition counts in cost report audit.")

    return CostReportSummary(
        source=source,
        source_url=source_url,
        source_sha256=sha,
        worksheets=worksheets,
        accepted=tuple(accepted),
        review_count=counts["review"],
        index_count=counts["index"],
    )


def read_cost_report(path, *, as_of=None) -> CostReportSummary:
    """Read and validate a local Conab cost report JSON file."""
    return parse_cost_report(_local_text(path, MAX_COST_REPORT_BYTES), as_of=as_of)


def portable_cost_reference(ref: ConabCostReference) -> dict:
    """Build a standalone single-reference payload compatible with browser Custos/Safra/Liquidez."""
    if not isinstance(ref, ConabCostReference):
        raise ValueError("Expected a ConabCostReference.")
    layer_dict = {
        name: {
            "brl_ha": getattr(ref, name).brl_ha_raw,
            "brl_sc60kg": getattr(ref, name).brl_sc60kg_raw,
            "cells": {
                "brl_ha": getattr(ref, name).cell_brl_ha,
                "brl_sc60kg": getattr(ref, name).cell_brl_sc60kg,
            },
        }
        for name in COST_LAYERS
    }
    return {
        "audit": {
            "source": ref.source_group,
            "url": ref.source_url,
            "sha256": ref.source_sha256,
            "worksheets": 1,
            "counts": {"accepted_local": 1, "review": 0, "index": 0},
            "use": "local only; selected reference; original source not authenticated automatically",
        },
        "sheets": [
            {
                "sheet": ref.sheet,
                "status": "accepted_local",
                "source_group": ref.source_group,
                "source_url": ref.source_url,
                "source_sha256": ref.source_sha256,
                "municipality": ref.municipality,
                "uf": ref.uf,
                "harvest": ref.harvest,
                "reference_month": ref.reference_month,
                "productivity_kg_ha": ref.productivity_kg_ha_raw,
                "technical_description": list(ref.technical_description),
                "crop_description": list(ref.crop_description),
                "calculation_basis": list(ref.calculation_basis),
                "report_type": list(ref.report_type),
                "cultivation_stage": ref.cultivation_stage,
                "productivity_basis": ref.productivity_basis,
                "costs": layer_dict,
            }
        ],
    }


def portable_cost_reference_json(ref: ConabCostReference) -> str:
    """Serialize a validated ConabCostReference as UTF-8 portable JSON and re-verify <=32 KiB limit."""
    payload = portable_cost_reference(ref)
    text = json.dumps(payload, ensure_ascii=False, indent=2) + "\n"
    if len(text.encode("utf-8")) > MAX_SELECTED_COST_BYTES:
        raise ValueError("Portable cost reference exceeds 32 KiB limit.")
    return text


def parse_selected_cost(text: str, *, as_of=None) -> ConabCostReference:
    """Parse a single portable Conab cost reference exported from Custos or CLI."""
    if not isinstance(text, str) or len(text.encode("utf-8")) > MAX_SELECTED_COST_BYTES:
        raise ValueError("Selected cost reference exceeds 32 KiB limit.")
    report = parse_cost_report(text, as_of=as_of)
    if len(report.accepted) != 1 or report.review_count != 0 or report.index_count != 0:
        raise ValueError("Expected a single accepted local Conab cost reference.")
    return report.accepted[0]


def read_selected_cost(path, *, as_of=None) -> ConabCostReference:
    """Read and validate a local portable Conab cost reference JSON file (<=32 KiB)."""
    return parse_selected_cost(_local_text(path, MAX_SELECTED_COST_BYTES), as_of=as_of)


def filter_cost_references(
    references: Sequence[ConabCostReference],
    *,
    product: str = "",
    uf: str = "",
    municipality: str = "",
    harvest: str = "",
    technical: str = "",
    min_productivity_kg_ha=None,
    max_productivity_kg_ha=None,
    from_month: str = "",
    to_month: str = "",
) -> tuple[ConabCostReference, ...]:
    """Filter accepted Conab cost references without mixing or averaging records."""
    min_y = (
        None
        if min_productivity_kg_ha is None
        else _bounded_input(min_productivity_kg_ha, _MAX_YIELD_VALUE, "min_productivity_kg_ha", allow_zero=True)
    )
    max_y = (
        None
        if max_productivity_kg_ha is None
        else _bounded_input(max_productivity_kg_ha, _MAX_YIELD_VALUE, "max_productivity_kg_ha", allow_zero=True)
    )
    if min_y is not None and max_y is not None and min_y > max_y:
        raise ValueError("Minimum productivity cannot exceed maximum productivity.")
    from_m = _month_str(from_month) if from_month else ""
    to_m = _month_str(to_month) if to_month else ""
    if from_m and to_m and from_m > to_m:
        raise ValueError("Initial month cannot follow final month.")
    tech_query = _norm_text(technical) if technical else ""

    selected: list[ConabCostReference] = []
    for ref in references:
        if not isinstance(ref, ConabCostReference):
            raise ValueError("Expected ConabCostReference entries.")
        if product and ref.source_group != product:
            continue
        if uf and ref.uf != uf:
            continue
        if municipality and ref.municipality != municipality:
            continue
        if harvest and ref.harvest != harvest:
            continue
        if tech_query:
            haystack = _norm_text(" ".join(ref.technical_description) + " " + " ".join(ref.crop_description))
            if tech_query not in haystack:
                continue
        if min_y is not None and ref.productivity_kg_ha < min_y:
            continue
        if max_y is not None and ref.productivity_kg_ha > max_y:
            continue
        if from_m and ref.reference_month < from_m:
            continue
        if to_m and ref.reference_month > to_m:
            continue
        selected.append(ref)

    selected.sort(key=lambda r: r.key)
    selected.sort(key=lambda r: r.reference_month, reverse=True)
    return tuple(selected)


def cost_cohort_key(ref: ConabCostReference) -> tuple:
    """Build the strict cohort identity preserving tech, yield, report method, and location."""
    if not isinstance(ref, ConabCostReference):
        raise ValueError("Expected a ConabCostReference.")
    harvest_pattern = _HARVEST_YEAR_RE.sub("<ano>", _norm_text(ref.harvest))
    return (
        ref.source_group,
        _norm_text(ref.municipality),
        ref.uf,
        harvest_pattern,
        ref.productivity_kg_ha,
        tuple(_norm_text(x) for x in ref.technical_description),
        tuple(_norm_text(x) for x in ref.crop_description),
        tuple(_norm_text(x) for x in ref.calculation_basis),
        tuple(_norm_text(x) for x in ref.report_type),
        ref.cultivation_stage,
        ref.productivity_basis,
    )


def comparable_cost_cohort(
    references: Sequence[ConabCostReference],
    selected: ConabCostReference,
) -> tuple[ConabCostReference, ...]:
    """Return strictly comparable nominal cost observations in ascending chronological order."""
    target = cost_cohort_key(selected)
    matches = [ref for ref in references if cost_cohort_key(ref) == target]
    matches.sort(key=lambda r: (r.reference_month, r.key))
    return tuple(matches)


def _validate_monthly_uniqueness(market_data, *, as_of=None) -> tuple:
    reports = summarize_market(market_data, as_of=as_of)
    for row in market_data[1]:
        if row[4] == "monthly":
            seen_months: set[str] = set()
            for day_str, _ in row[6]:
                month = day_str[:7]
                if month in seen_months:
                    raise ValueError("Monthly market series cannot contain multiple observations in one month.")
                seen_months.add(month)
    return reports


def _expected_market_labels(ref: ConabCostReference) -> set[str]:
    return {
        _norm_text(f"{ref.municipality} - {ref.uf}"),
        _norm_text(f"{ref.municipality}/{ref.uf}"),
        _norm_text(f"{ref.municipality} ({ref.uf})"),
    }


def _eligible_matches_for_ref(ref: ConabCostReference, market_data) -> tuple[CompatiblePriceMatch, ...]:
    product = COST_MARKET_MAP.get(ref.source_group)
    if not product:
        return ()
    labels = _expected_market_labels(ref)
    found: list[CompatiblePriceMatch] = []
    for row in market_data[1]:
        s_product, s_market, unit, kind, frequency, source, points = row
        if (
            s_product == product
            and unit == "BRL/sc60kg"
            and kind == "producer"
            and frequency == "monthly"
            and source in ELIGIBLE_PRICE_SOURCES
            and _norm_text(s_market) in labels
        ):
            for day_str, price_str in points:
                if day_str[:7] == ref.reference_month:
                    found.append(
                        CompatiblePriceMatch(
                            product=s_product,
                            market=s_market,
                            unit=unit,
                            kind=kind,
                            frequency=frequency,
                            source=source,
                            date=day_str,
                            month=day_str[:7],
                            price=D(price_str),
                        )
                    )
    found.sort(key=lambda m: (m.date, m.source, m.market))
    return tuple(found)


def match_cost_prices(
    ref: ConabCostReference,
    market_data,
    *,
    as_of=None,
) -> tuple[CompatiblePriceMatch, ...]:
    """Find strictly compatible local monthly producer prices (BRL/sc60kg, municipality/UF, month)."""
    if not isinstance(ref, ConabCostReference):
        raise ValueError("Expected a ConabCostReference.")
    _validate_monthly_uniqueness(market_data, as_of=as_of)
    return _eligible_matches_for_ref(ref, market_data)


def compare_cost_to_price(
    ref: ConabCostReference,
    price_match: CompatiblePriceMatch,
    *,
    commercial_compatibility_confirmed: bool,
) -> CostPriceComparison:
    """Compare a Conab reference cost against an explicitly confirmed compatible producer price."""
    if commercial_compatibility_confirmed is not True:
        raise ValueError("Commercial, quality, and harvest compatibility must be explicitly confirmed.")
    if not isinstance(ref, ConabCostReference) or not isinstance(price_match, CompatiblePriceMatch):
        raise ValueError("Expected ConabCostReference and CompatiblePriceMatch.")
    expected_product = COST_MARKET_MAP.get(ref.source_group)
    if (
        not expected_product
        or price_match.product != expected_product
        or price_match.unit != "BRL/sc60kg"
        or price_match.kind != "producer"
        or price_match.frequency != "monthly"
        or price_match.source not in ELIGIBLE_PRICE_SOURCES
        or _norm_text(price_match.market) not in _expected_market_labels(ref)
        or price_match.month != ref.reference_month
        or price_match.date[:7] != price_match.month
    ):
        raise ValueError("Price match metadata is not compatible with this Conab cost reference.")
    price = _bounded_input(price_match.price, _MAX_PRICE_VALUE, "producer price")

    with localcontext() as ctx:
        ctx.prec = 40
        v_cost = ref.variavel.brl_sc60kg
        o_cost = ref.operacional.brl_sc60kg
        t_cost = ref.total.brl_sc60kg
        spread_v = price - v_cost
        spread_o = price - o_cost
        spread_t = price - t_cost
        pct_v = (price / v_cost * 100) if v_cost > 0 else None
        pct_o = (price / o_cost * 100) if o_cost > 0 else None
        pct_t = price / t_cost * 100
        if price < v_cost:
            band = "below_variavel"
        elif price < o_cost:
            band = "covers_variavel_only"
        elif price < t_cost:
            band = "covers_operacional_only"
        else:
            band = "covers_total"
        return CostPriceComparison(
            reference=ref,
            price_match=price_match,
            spread_over_variavel=spread_v,
            spread_over_operacional=spread_o,
            spread_over_total=spread_t,
            price_to_variavel_pct=pct_v,
            price_to_operacional_pct=pct_o,
            price_to_total_pct=pct_t,
            coverage_band=band,
        )


def compare_costs_to_market(
    references: Sequence[ConabCostReference],
    market_data,
    *,
    commercial_compatibility_confirmed: bool,
    as_of=None,
) -> tuple[CostPriceComparison, ...]:
    """Match and compare Conab references against a validated market file once confirmation is granted."""
    if commercial_compatibility_confirmed is not True:
        raise ValueError("Commercial, quality, and harvest compatibility must be explicitly confirmed.")
    _validate_monthly_uniqueness(market_data, as_of=as_of)
    comparisons: list[CostPriceComparison] = []
    for ref in references:
        if not isinstance(ref, ConabCostReference):
            raise ValueError("Expected ConabCostReference entries.")
        for match in _eligible_matches_for_ref(ref, market_data):
            comparisons.append(
                compare_cost_to_price(
                    ref,
                    match,
                    commercial_compatibility_confirmed=True,
                )
            )
    comparisons.sort(
        key=lambda c: (
            c.reference.reference_month,
            c.reference.key,
            c.price_match.date,
            c.price_match.source,
        )
    )
    return tuple(comparisons)


def reference_cost_scenario(
    ref: ConabCostReference,
    area_ha,
    expected_price_brl_sc60kg,
) -> ReferenceCostScenario:
    """Compute a conditional economic crop scenario using a Conab reference yield and per-ha costs."""
    if not isinstance(ref, ConabCostReference):
        raise ValueError("Expected a ConabCostReference.")
    area = _bounded_input(area_ha, _MAX_AREA_VALUE, "area_ha")
    price = _bounded_input(
        expected_price_brl_sc60kg, _MAX_PRICE_VALUE, "expected_price_brl_sc60kg", allow_zero=True
    )
    with localcontext() as ctx:
        ctx.prec = 40
        quantity = area * ref.productivity_kg_ha / D(60)
        revenue = quantity * price
        var_cost = area * ref.variavel.brl_ha
        op_cost = area * ref.operacional.brl_ha
        tot_cost = area * ref.total.brl_ha
        break_even_price = tot_cost / quantity
        break_even_yield = (ref.total.brl_ha / price) if price > 0 else None
        return ReferenceCostScenario(
            reference=ref,
            area_ha=area,
            expected_price_brl_sc60kg=price,
            quantity_sc60kg=quantity,
            revenue=revenue,
            variable_cost=var_cost,
            operating_cost=op_cost,
            total_cost=tot_cost,
            result_over_variable=revenue - var_cost,
            result_over_operating=revenue - op_cost,
            result_over_total=revenue - tot_cost,
            break_even_price_brl_sc60kg=break_even_price,
            break_even_yield_sc60kg_ha=break_even_yield,
        )


def cost_comparison_csv(comparisons: Sequence[CostPriceComparison]) -> str:
    """Export confirmed nominal Conab cost-vs-price comparisons as UTF-8 CSV with provenance."""
    from io import StringIO
    import csv

    if not isinstance(comparisons, Sequence) or isinstance(comparisons, (str, bytes)):
        raise ValueError("Expected a sequence of CostPriceComparison.")
    output = StringIO(newline="")
    writer = csv.writer(output, lineterminator="\n")
    writer.writerow(
        (
            "source_group",
            "municipality",
            "uf",
            "harvest",
            "reference_month",
            "sheet",
            "source_sha256",
            "productivity_kg_ha",
            "variavel_brl_sc60kg",
            "variavel_cell",
            "operacional_brl_sc60kg",
            "operacional_cell",
            "total_brl_sc60kg",
            "total_cell",
            "price_product",
            "price_market",
            "price_source",
            "price_date",
            "producer_price_brl_sc60kg",
            "spread_over_variavel_brl_sc60kg",
            "spread_over_operacional_brl_sc60kg",
            "spread_over_total_brl_sc60kg",
            "price_to_variavel_pct",
            "price_to_operacional_pct",
            "price_to_total_pct",
            "coverage_band",
        )
    )
    for item in comparisons:
        if not isinstance(item, CostPriceComparison):
            raise ValueError("Expected CostPriceComparison items.")
        r = item.reference
        p = item.price_match
        writer.writerow(
            (
                _csv_text(r.source_group),
                _csv_text(r.municipality),
                _csv_text(r.uf),
                _csv_text(r.harvest),
                _csv_text(r.reference_month),
                _csv_text(r.sheet),
                _csv_text(r.source_sha256),
                r.productivity_kg_ha_raw,
                r.variavel.brl_sc60kg_raw,
                _csv_text(r.variavel.cell_brl_sc60kg),
                r.operacional.brl_sc60kg_raw,
                _csv_text(r.operacional.cell_brl_sc60kg),
                r.total.brl_sc60kg_raw,
                _csv_text(r.total.cell_brl_sc60kg),
                _csv_text(p.product),
                _csv_text(p.market),
                _csv_text(p.source),
                _csv_text(p.date),
                p.price,
                item.spread_over_variavel,
                item.spread_over_operacional,
                item.spread_over_total,
                "" if item.price_to_variavel_pct is None else item.price_to_variavel_pct,
                "" if item.price_to_operacional_pct is None else item.price_to_operacional_pct,
                "" if item.price_to_total_pct is None else item.price_to_total_pct,
                _csv_text(item.coverage_band),
            )
        )
    return output.getvalue()
