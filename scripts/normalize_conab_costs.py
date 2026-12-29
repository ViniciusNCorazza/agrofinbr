"""Local Conab crop-cost normalization, with a disposition for every worksheet.

Accept explicit R$/ha and R$/60 kg for the existing browser report. Optionally
produce a separate native R$/t report with explicit productivity, provenance
and independently reconciled cost layers. Preserve source values.
Not a public price feed. Never publish or infer missing values.
"""
import argparse
import hashlib
import io
import json
import re
import zipfile
from collections import Counter
from datetime import date, datetime
from decimal import Decimal, InvalidOperation, localcontext
from pathlib import Path

from inspect_conab_costs import BASE, FILES, MAX_FILE, get, normalized

D = Decimal
UFS = set("AC AL AP AM BA CE DF ES GO MA MG MS MT PA PB PE PI PR RJ RN RO RR RS SC SE SP TO".split())
MONTHS = {m: i for i, names in enumerate(("JAN JANEIRO","FEV FEVEREIRO","MAR MARCO","ABR ABRIL","MAI MAIO","JUN JUNHO","JUL JULHO","AGO AGOSTO","SET SETEMBRO","OUT OUTUBRO","NOV NOVEMBRO","DEZ DEZEMBRO"),1) for m in names.split()}
LAYER = {"variavel": "CUSTO VARIAVEL", "operacional": "CUSTO OPERACIONAL", "total": "CUSTO TOTAL"}
CROPS = {"soja": "SOJA", "milho1": "MILHO", "milho2": "MILHO", "arabica": "CAFE", "conilon": "CAFE",
         "trigo": "TRIGO", "sorgo": "SORGO", "aveia": "AVEIA",
         "cevada": "CEVADA", "canola": "CANOLA", "girassol": "GIRASSOL", "mamona": "MAMONA"}


class Review(ValueError):
    """Expected source ambiguity; optional local diagnostic, never acceptance."""

    def __init__(self, reason, details=None):
        super().__init__(reason)
        self.details = details


def need(ok, reason, details=None):
    if not ok:
        raise Review(reason, details)


def norm(v):
    return " ".join(normalized(v).split()) if isinstance(v, str) else ""


def blank(v):
    return v is None or isinstance(v, str) and not v.strip()


def cell(r, c):
    name = ""
    while c >= 0:
        c, rem = divmod(c, 26)
        name = chr(65 + rem) + name
        c -= 1
    return name + str(r + 1)


def number(v):
    # No numeric-looking text in the actual cost cells. Preserve true zeros.
    need(type(v) in (int, float, D), "non_numeric_cost")
    try:
        n = D(str(v))
    except InvalidOperation as e:
        raise Review("non_numeric_cost") from e
    need(n.is_finite() and 0 <= n <= D("1000000000"), "invalid_cost")
    return n


def br_decimal(v):
    # Only explicitly declared productivity text; numeric cost cells use number().
    need(re.fullmatch(r"(?:\d{1,3}(?:\.\d{3})+|\d+)(?:,\d+)?", v) is not None,
         "ambiguous_productivity")
    return D(v.replace(".", "").replace(",", "."))


def date_month(v, cutoff, harvest_year=None):
    if isinstance(v, (date, datetime)):
        y, m = v.year, v.month
    elif isinstance(v, str):
        s = norm(v).strip().replace(" ", "")
        md = re.fullmatch(r"(\d{1,2}|[A-Z]+)[/-](\d{2}|\d{4})", s)
        full = re.fullmatch(r"(\d{1,2})[./-](\d{1,2})[./-](\d{2}|\d{4})", s)
        def year(raw):
            if len(raw)==4:
                return int(raw)
            need(harvest_year is not None,"ambiguous_reference_year")
            candidates=[y for y in range(harvest_year-2,harvest_year+3) if y%100==int(raw)]
            return unique(candidates,"ambiguous_reference_year")
        if full:
            day,m=map(int,full.groups()[:2]);y=year(full[3])
            try:
                date(y, m, day)
            except ValueError:
                raise Review("invalid_reference_date")
        elif md:
            a, y = md.groups()
            y = year(y)
            m = int(a) if a.isdigit() else MONTHS.get(a, 0)
        else:
            raise Review("unknown_reference_date")
    else:
        raise Review("unknown_reference_date")
    need(1990 <= y <= cutoff.year and 1 <= m <= 12, "invalid_reference_date")
    need((y, m) <= (cutoff.year, cutoff.month), "future_reference_date")
    return f"{y:04d}-{m:02d}"


def unique(items, reason):
    need(len(items) == 1, reason)
    return items[0]


def cost_header_unit(label):
    """Classify explicit units; a suffix is not a complete mass declaration."""
    token = norm(label).strip("()").replace(" ", "")
    if token in ("R$/60KG", "CUSTO/60KG", "CUSTO/SACO(JUTA)-60KG"):
        return "sc60kg"
    if token in ("R$/50KG", "CUSTO/50KG"):
        return "sc50kg"
    if token in ("R$/T", "R$/TON", "R$/TONELADA"):
        return "tonne"
    if token in ("R$/SC", "R$/SACA"):
        return "sack_mass_unspecified"
    if token in ("R$/HA", "CUSTOPORHA"):
        return "hectare"
    if token.startswith(("R$/", "CUSTO/")):
        return "other_cost_unit"
    return None


def header_unit_evidence(rows):
    return [{"cell": cell(r, c), "unit": unit}
            for r, row in enumerate(rows[:20]) for c, value in enumerate(row)
            if (unit := cost_header_unit(value)) is not None]


def _has_sack_mass_declaration(rows, r):
    return any(
        (norm(v).startswith("UNIDADE DE PRODUTO") and j + 2 < len(rr)
         and rr[j + 1] == 60 and norm(rr[j + 2]) == "KG") or
        (isinstance(v, str) and re.fullmatch(r"(?:SC|SCS)\s*-?\s*(?:DE\s+)?60\s*KG/HA", norm(v)) is not None)
        for rr in rows[:r] for j, v in enumerate(rr)
    )


def _participation_end_col(rows, r, labels, start_after):
    return next(
        (i for i in range(start_after + 1, len(labels))
         if labels[i] == "%" or labels[i].startswith("PARTICIPACAO") or
         (r > 0 and i < len(rows[r - 1]) and
          (norm(rows[r - 1][i]), labels[i]) in {("PARTI-", "CIPACAO"), ("PARTICI-", "PACAO")})),
        None,
    )


def _header_row_columns(rows, r, row, target, *, explicit_exclusive=False):
    labels = [norm(v).strip("()").replace(" ", "") for v in row]
    hectares = [i for i, t in enumerate(labels) if t in ("R$/HA", "CUSTOPORHA")]
    # Exclusive mode (e.g. mamona with 50-kg and 60-kg layouts) accepts only
    # explicit 60-kg headers, never a sack abbreviation.
    mass_declared = target == "sc60kg" and not explicit_exclusive and _has_sack_mass_declaration(rows, r)
    product_columns = [
        i for i, t in enumerate(labels)
        if cost_header_unit(row[i]) == target
        or (mass_declared and t in ("R$/SC", "R$/SACA"))
    ]
    return labels, hectares, product_columns


def classify_header_rejection(rows, target="sc60kg", matching_rows=(), *, explicit_exclusive=False):
    """Classify why a cost table header failed verification without exposing cell values."""
    if len(matching_rows) > 1:
        return ["multiple_matching_header_rows"]
    causes = set()
    target_units = (target, "sack_mass_unspecified") if target == "sc60kg" else (target,)
    for r, row in enumerate(rows[:20]):
        if not any(cost_header_unit(v) in target_units for v in row):
            continue
        labels, hectares, product_columns = _header_row_columns(
            rows, r, row, target, explicit_exclusive=explicit_exclusive)
        if target == "sc60kg" and not product_columns and any(
            cost_header_unit(v) == "sack_mass_unspecified" for v in row
        ):
            causes.add("sack_mass_not_declared")
        if len(hectares) == 0:
            causes.add("missing_hectare_column")
        elif len(hectares) > 1:
            causes.add("multiple_hectare_columns")
        if len(product_columns) > 1:
            causes.add("multiple_product_columns")
        if len(hectares) == 1 and len(product_columns) == 1:
            h, s = hectares[0], product_columns[0]
            if (target == "tonne" or explicit_exclusive) and any(
                cost_header_unit(v) is not None for i, v in enumerate(row) if i not in (h, s)
            ):
                causes.add("extra_monetary_column_same_row")
            end = _participation_end_col(rows, r, labels, s)
            if end is None:
                causes.add("missing_participation_column")
            elif not (0 < h < s < end):
                causes.add("column_order_unexpected")
    return sorted(causes) if causes else ["no_target_unit_header"]


def header(rows, target="sc60kg", *, explicit_exclusive=False):
    need(target in ("sc60kg", "tonne"), "unsupported_cost_unit")
    candidates = []
    for r, row in enumerate(rows[:20]):
        # Only explicit 60-kg units, or a sack abbreviation whose mass is
        # explicitly stated in a separate product-unit/productivity header.
        labels, hectares, product_columns = _header_row_columns(
            rows, r, row, target, explicit_exclusive=explicit_exclusive)
        if len(hectares) != 1 or len(product_columns) != 1:
            continue
        h, s = hectares[0], product_columns[0]
        if (target == "tonne" or explicit_exclusive) and any(cost_header_unit(v) is not None
                                     for i, v in enumerate(row) if i not in (h, s)):
            # Multiple monetary columns need a separately verified layout.
            continue
        end = _participation_end_col(rows, r, labels, s)
        if end is not None and 0 < h < s < end:
            # Bands are bounded by explicit header labels, not inferred values.
            candidates.append((r, h, s, end))
    matching_rows = [candidate[0] + 1 for candidate in candidates]
    if target == "tonne" and candidates:
        monetary_rows = [i + 1 for i, row in enumerate(rows[:20])
                         if any(cost_header_unit(value) for value in row)]
        need(len(monetary_rows) == 1, "unverified_cost_columns",
             {"unit_headers": header_unit_evidence(rows), "matching_header_rows": matching_rows,
              "rejection_causes": ["monetary_headers_on_multiple_rows"]})
    need(len(candidates) == 1, "unverified_cost_columns",
         {"unit_headers": header_unit_evidence(rows),
          "matching_header_rows": matching_rows,
          "rejection_causes": classify_header_rejection(
              rows, target, matching_rows, explicit_exclusive=explicit_exclusive)})
    r, h, s, end = candidates[0]
    need(any(norm(v) == "DISCRIMINACAO" for row in rows[max(0,r-2):r+1] for v in row),
         "missing_discrimination_header")
    return r, h, s, end


def classify_productivity_pattern(value):
    """Classify unparsed productivity cell shape without exposing raw text."""
    if value == "__unsupported_cell_type__":
        return "unsupported_cell_type"
    if not isinstance(value, str):
        return "non_string_type"
    s = value.strip()
    ns = norm(s)
    if re.search(r"\d[\d.,]*\s*(?:-|–|—|\bA\b|\bATE\b)\s*\d[\d.,]*", ns):
        return "range_text"
    if re.fullmatch(r"[\d.,]+\s*kg\s*/\s*ha", s, re.I):
        return "number_with_kg_ha_no_space"
    if re.fullmatch(r"[\d.,]+\s*ha", s, re.I):
        return "number_with_ha_only"
    if re.fullmatch(r"[\d.,]+\s*(?:sc|scs|saca|sacas)(?:[\s/-].*)?", s, re.I):
        return "number_with_sack_unit"
    if re.fullmatch(r"[\d.,]+\s*[a-zA-Z/%].*", s):
        return "number_with_other_unit"
    if re.fullmatch(r"[\d.,]+", s):
        return "plain_decimal_text"
    return "non_numeric_text"


def header_metadata(rows, r, source, cutoff, *, native_tonne=False, sheet_name=None):
    fields = [(i, j, v) for i, row in enumerate(rows[:r]) for j, v in enumerate(row) if not blank(v)]
    texts = [(i,j,v) for i,j,v in fields if isinstance(v, str)]
    harvest_candidates=[(i,j,v) for i,j,v in texts
                        if re.match(r"^(?:(?:[123]A|PRIMEIRA|SEGUNDA|TERCEIRA)\s+)?SAFRA\b",norm(v))
                        and re.search(r"\b(?:19|20)\d{2}\b",v)]
    harvest_groups={norm(v):(i,j,v) for i,j,v in reversed(harvest_candidates)}
    harvest=unique(list(harvest_groups.values()),"ambiguous_harvest")
    ri, cj, raw_harvest = harvest
    raw_harvest = raw_harvest.strip()
    harvest_year=int(re.search(r"\b(?:19|20)\d{2}\b",raw_harvest)[0])
    match = re.fullmatch(r"(.*?\b(?:19|20)\d{2}(?:/\d{2,4})?)\s*-\s*(.+?)\s*-\s*([A-Z]{2})", raw_harvest, re.I)
    location_candidates=[(i,j,v.split(":",1)[1].strip()) for i,j,v in texts if norm(v).startswith("LOCAL:")]
    if native_tonne and source == "trigo" and not match and not location_candidates and ri + 1 < r:
        # Early wheat sheets put the place below the harvest. Require the
        # written municipality and UF, independently corroborated by the tab and year.
        line = rows[ri + 1]
        if cj < len(line) and sum(not blank(value) for value in line) == 1:
            place = re.fullmatch(r"([^/(),;]+?)\s+-\s+([A-Z]{2})", norm(line[cj]))
            if place and norm(sheet_name) == f"{place[1]}-{place[2]}-{harvest_year}":
                location_candidates.append((ri + 1, cj, line[cj].strip()))
    locations=list({norm(v):(i,j,v) for i,j,v in reversed(location_candidates)}.values())
    if match:
        harvest_label, municipality, uf = match.groups()
        location_cell = cell(ri,cj)
        if locations:
            _,_,other = unique(locations, "ambiguous_location")
            need(norm(other.replace("-", " ")) == norm((municipality+" "+uf).replace("-", " ")),
                 "conflicting_locations")
    else:
        harvest_label = raw_harvest
        li,lj,loc = unique(locations, "missing_location")
        lm = (re.fullmatch(r"(.+?)\s*[-/–—]\s*([A-Z]{2})",loc,re.I) or
              re.fullmatch(r"(.+?)\s*\(([A-Z]{2})\)",loc,re.I) or
              re.fullmatch(r"(.+?)\s+([A-Z]{2})",loc,re.I))
        need(lm is not None,"unverified_location")
        municipality,uf = lm.groups()
        location_cell=cell(li,lj)
    uf=uf.upper()
    need(uf in UFS and municipality.strip() and not any(c in municipality for c in ("(",")",",","/",";")),"unverified_location")
    technical=[(i,j,v.strip()) for i,j,v in texts
               if re.search(r"\b(PLANTIO|CULTIVO|TECNOLOGIA|CONVENCIONAL|IRRIGAD[OA]|SEQUEIRO|MECANIZAD[OA]|AGRICULTURA|TRANSGENIC[OA]S?|OGM|PD|SISTEMA DE PRODUCAO)\b",norm(v))
               and not norm(v).startswith(("ETAPA DE CULTIVO:","CICLO DE CULTURA:","CUSTO DE PRODUCAO ESTIMADO","CUSTO DE PRODUCAO EFETIVO"))]
    # An enterprise heading alone is not a technical production system.
    need(bool(technical),"missing_technical_system")
    crop_texts=[(i,j,v.strip()) for i,j,v in texts if re.search(r"\b"+CROPS[source]+r"\b",norm(v))]
    need(bool(crop_texts),"crop_mismatch")
    if source in ("arabica","conilon"):
        other="CONILON" if source=="arabica" else "ARABICA"
        need(not any(re.search(r"\b"+other+r"\b",norm(v)) for _,_,v in crop_texts),"coffee_variety_conflict")
    report=[(i,j,v.strip()) for i,j,v in texts if norm(v).startswith(("TIPO DO RELATORIO:","CUSTO DE PRODUCAO ESTIMADO"))
            or re.match(r"^CUSTO DE PRODUCAO EFETIVO(?:$|\s+-\s+)", norm(v))]
    need(bool(report),"missing_report_type")
    stages=[]
    for i,j,v in texts:
        m=re.search(r"(?:^|\s+-\s+)ETAPA(?: DE CULTIVO)?\s*:\s*(.+)$",v,re.I)
        if m:
            stages.append((i,j,m[1].strip()))
    need(len(stages)<=1,"ambiguous_stage")
    if source in ("arabica","conilon"):
        need(len(stages)==1,"coffee_stage_not_declared")
    references=[]
    for i,j,v in texts:
        t=norm(v)
        if t.startswith("MES/ANO:"):
            references.append((date_month(v.split(":",1)[1],cutoff,harvest_year),cell(i,j)))
        elif t.startswith("A PRECOS DE:"):
            values=[(k,rows[i][k]) for k in range(j+1,len(rows[i])) if not blank(rows[i][k])]
            need(bool(values),"missing_reference_date")
            k,value=values[0]
            references.append((date_month(value,cutoff,harvest_year),cell(i,k)))
        elif t.startswith("A PRECOS DE "):
            references.append((date_month(v.strip()[len("A preços de "):],cutoff,harvest_year),cell(i,j)))
    month,reference_cell=unique(references,"ambiguous_reference_date")
    candidates=[(i,j,v) for i,j,v in texts if norm(v).startswith("PRODUTIVIDADE")]
    if not candidates:
        # Older tables explicitly label a productivity range and its mean.
        candidates=[(i,j,v) for i,j,v in texts if norm(v)=="MEDIA:" and
                    any(norm(x).startswith("FAIXA DE PRODUTIVIDADE:") for x in rows[i][:j])]
    pi,pj,pv=unique(candidates,"ambiguous_productivity")
    # A text quantity is permitted only in a declared productivity field,
    # never in monetary cells. Accept kg/ha and, for native tonne, t/ha.
    def explicit_quantity(value):
        if not isinstance(value, str):
            return None
        m = re.fullmatch(r"([\d.,]+)\s+(kg|t)\s*/\s*ha", value.strip(), re.I)
        if m and (m[2].lower() == "kg" or native_tonne):
            return br_decimal(m[1]), m[2].lower()+"/ha", value.strip()[m.start(2):]
        return None

    tail=pv.split(":",1)[1].strip() if ":" in pv else ""
    basis="explicit_per_hectare"
    direct=explicit_quantity(tail)
    if direct:
        qty,unit,original_unit=direct
        p_cells=[cell(pi,pj)]
    else:
        later=[(k,rows[pi][k]) for k in range(pj+1,len(rows[pi])) if not blank(rows[pi][k])]
        need(bool(later),"ambiguous_productivity")
        k,q=later[0]
        embedded_explicit=explicit_quantity(q)
        if embedded_explicit:
            need(not tail and all(norm(v) in ("EX-ANT","EX-POST") for _,v in later[1:]),
                 "ambiguous_productivity")
            qty,unit,original_unit=embedded_explicit
            p_cells=[cell(pi,pj),cell(pi,k)]
        else:
            need(len(later)>=2,"ambiguous_productivity")
            l,u=later[1]
            embedded=re.fullmatch(r"([\d.,]+)\s+KG",norm(q))
            # Only the verified intermediate sack layout may use a kg-only
            # label, and only with full monetary reconciliation.
            intermediate=(not native_tonne and norm(pv)=="PRODUTIVIDADE" and len(rows[pi])>=13 and
                          norm(u) in ("EX-ANT","EX-POST") and
                          any(norm(v)=="CUSTO DE PRODUCAO - RESUMO" for _,_,v in texts) and
                          any(norm(v).startswith("CICLO DE CULTURA:") for _,_,v in texts))
            if embedded and intermediate:
                qty=br_decimal(embedded[1]);unit="kg/ha";original_unit="kg"
                basis="per_hectare_verified_by_cost_reconciliation"
                p_cells=[cell(pi,pj),cell(pi,k)]
            else:
                try:
                    qty=number(q)
                except Review as exc:
                    reason="non_numeric_productivity" if str(exc)=="non_numeric_cost" else "invalid_productivity"
                    details={"cell":cell(pi,k),"value_type":type(q).__name__}
                    if reason=="non_numeric_productivity":
                        details["pattern"]=classify_productivity_pattern(q)
                    raise Review(reason,details) from exc
                original_unit=str(u).strip()
                unit=norm(u).replace(" ","")
                explicit_units=("SCS-60KG/HA","SC-DE60KG/HA","SC-60KG/HA")
                if native_tonne:
                    need(unit in ("KG/HA","T/HA"),"unknown_productivity_unit")
                    unit=unit.lower()
                elif unit=="KG/HA":
                    unit="kg/ha"
                else:
                    need(unit in ("SC/HA","SCS/HA",*explicit_units),"unknown_productivity_unit")
                    explicit=unit in explicit_units or any(
                        norm(v).startswith("UNIDADE DE PRODUTO") and
                        j+2<len(rows[i]) and rows[i][j+1]==60 and norm(rows[i][j+2])=="KG"
                        for i,j,v in texts)
                    need(explicit,"unknown_sack_mass")
                    unit="sc60kg/ha"
                p_cells=[cell(pi,pj),cell(pi,k),cell(pi,l)]
    kg=qty*{"kg/ha":1,"t/ha":1000,"sc60kg/ha":60}[unit]
    need(0<kg<=D("1000000"),"invalid_productivity")
    return {"municipality":municipality.strip(),"uf":uf,"harvest":harvest_label,
            "reference_month":month,"reference_year_context":harvest_year,"technical_description":[v for _,_,v in technical],
            "report_type":[v for _,_,v in report],"cultivation_stage":stages[0][2] if stages else None,
            "crop_description":[v for _,_,v in crop_texts],
            "source_header_text":[{"cell":cell(i,j),"text":v.strip()} for i,j,v in texts],
            "calculation_basis":[v.strip() for _,_,v in texts if norm(v) in ("EX-ANT","EX-POST")],
            "productivity_original":str(qty),"productivity_unit_as_written":original_unit,
            "productivity_basis":basis,"productivity_unit":unit,"productivity_kg_ha":str(kg),
            "metadata_cells":{"harvest":cell(ri,cj),"harvest_repeated":[cell(i,j) for i,j,_ in harvest_candidates],
                              "location":location_cell,"location_repeated":[cell(i,j) for i,j,_ in location_candidates],"reference":reference_cell,
                              "productivity":p_cells,"technical":[cell(i,j) for i,j,_ in technical],
                              "report":[cell(i,j) for i,j,_ in report],
                              "cultivation_stage":[cell(i,j) for i,j,_ in stages],
                              "crop":[cell(i,j) for i,j,_ in crop_texts]}}


def band(row, lo, hi, r):
    entries=[(j,row[j]) for j in range(lo,min(hi,len(row))) if not blank(row[j])]
    need(len(entries) == 1, "ambiguous_cost_value",
         {"row": r + 1, "band_start": cell(r, lo),
          "band_end": cell(r, hi - 1), "nonblank_cells": [cell(r, j) for j, _ in entries]})
    j,v=entries[0]
    try:
        return number(v),cell(r,j)
    except Review as e:
        raise Review(str(e), {"cell": cell(r,j), "value_type": type(v).__name__}) from e


def classify_reconciliation_mismatch(brl_ha, brl_product, quantity, tolerance):
    """Bucket a cost-layer unit discrepancy without exposing raw monetary values."""
    with localcontext() as ctx:
        ctx.prec = 40
        diff = abs(brl_ha / quantity - brl_product)
        if diff <= D("0.05"):
            magnitude_band = "le_0.05"
        elif diff <= D("0.10"):
            magnitude_band = "le_0.10"
        elif diff <= D("0.50"):
            magnitude_band = "le_0.50"
        elif diff <= D("2.00"):
            magnitude_band = "le_2.00"
        elif diff <= D("10.00"):
            magnitude_band = "le_10.00"
        else:
            magnitude_band = "gt_10.00"

        mult = diff / tolerance
        if mult <= 2:
            tolerance_multiple_band = "le_2x"
        elif mult <= 5:
            tolerance_multiple_band = "le_5x"
        elif mult <= 20:
            tolerance_multiple_band = "le_20x"
        else:
            tolerance_multiple_band = "gt_20x"

        if brl_product == 0:
            factor_hint = "zero_product_cost"
        else:
            ratio = (brl_ha / brl_product) / quantity
            if D("0.95") <= ratio <= D("1.05"):
                factor_hint = "near_1x"
            elif D("9.5") <= ratio <= D("10.5") or D("0.095") <= ratio <= D("0.105"):
                factor_hint = "near_10x_or_0.1x"
            elif D("57") <= ratio <= D("63") or D("0.0158") <= ratio <= D("0.0175"):
                factor_hint = "near_60x_or_1_60x"
            elif D("950") <= ratio <= D("1050") or D("0.00095") <= ratio <= D("0.00105"):
                factor_hint = "near_1000x_or_1_1000x"
            else:
                factor_hint = "other_factor"
    return {
        "magnitude_band": magnitude_band,
        "tolerance_multiple_band": tolerance_multiple_band,
        "factor_hint": factor_hint,
    }


def collect_cost_layers(rows, r, h, s, end, meta, *, native_tonne=False):
    """Inspect both columns of every layer independently, retaining first-error order."""
    issues = []
    values = {}

    def add(reason, details, layer=None, unit=None):
        issue = {"reason": reason, "details": details}
        if layer is not None:
            issue["layer"] = layer
        if unit is not None:
            issue["unit"] = unit
        issues.append(issue)

    with localcontext() as ctx:
        ctx.prec = 40
        product_unit = "brl_t" if native_tonne else "brl_sc60kg"
        quantity = D(meta["productivity_kg_ha"]) / (1000 if native_tonne else 60)
        # Independent native-unit tolerance: two cents per declared product
        # unit plus one cent per hectare, expressed in that same unit.
        tolerance = D(".02") + D(".01") / quantity
        for key, prefix in LAYER.items():
            matches = [(i, row) for i, row in enumerate(rows[r+1:], r+1)
                       if any(norm(v) == prefix or norm(v).startswith(prefix+" (") for v in row[:h])]
            if len(matches) != 1:
                add("missing_or_repeated_"+key,
                    {"layer": key, "matching_rows": [i+1 for i, _ in matches]}, key)
                continue
            i, row = matches[0]
            cells = {}
            amounts = {}
            for unit, lo, hi in (("brl_ha", h, s), (product_unit, s, end)):
                try:
                    amounts[unit], cells[unit] = band(row, lo, hi, i)
                except Review as exc:
                    add(str(exc), exc.details, key, unit)
            if len(amounts) != 2:
                continue
            residual = amounts["brl_ha"] / quantity - amounts[product_unit]
            if abs(residual) > tolerance:
                mismatch = classify_reconciliation_mismatch(
                    amounts["brl_ha"], amounts[product_unit], quantity, tolerance
                )
                add("inconsistent_unit_"+key,
                    {"layer": key, "cells": cells,
                     "productivity_cells": meta["metadata_cells"]["productivity"],
                     "residual_"+product_unit: str(residual),
                     "tolerance_"+product_unit: str(tolerance),
                     **mismatch}, key)
            values[key] = {**{unit: str(value) for unit, value in amounts.items()},
                           "cells": cells}
    if len(values) == len(LAYER):
        for unit in ("brl_ha", product_unit):
            a, b, c = (D(values[k][unit]) for k in LAYER)
            if not 0 <= a <= b <= c or c <= 0:
                add("invalid_cost_layer_order",
                    {"cells": {k: values[k]["cells"][unit] for k in LAYER}}, unit=unit)
    return values, issues


def normalize_sheet(rows, name, source, url, sha, cutoff):
    if norm(name) == "INDICE":
        return {"sheet": name, "status": "index"}
    if source not in CROPS:
        return {"sheet": name, "status": "review", "reason": "livestock_monthly_layout_not_normalized"}
    try:
        need(bool(rows), "empty_sheet")
        # Mamona has documented 50-kg and 60-kg layouts in one workbook.
        # Accept only explicit, unambiguous 60-kg headers; never re-label 50 kg.
        r,h,s,end = header(rows, explicit_exclusive=source=="mamona")
        meta = header_metadata(rows,r,source,cutoff)
        values, issues = collect_cost_layers(rows,r,h,s,end,meta)
        if issues:
            # No accepted cost payload is exposed for a quarantined worksheet.
            result = {"sheet": name, "status": "review", "reason": issues[0]["reason"],
                      "review_issues": issues}
            if issues[0]["details"] is not None:
                result["review_details"] = issues[0]["details"]
            return result
        return {"sheet":name,"status":"accepted_local","source_group":source,"source_url":url,
                "source_sha256":sha,"column_headers":{"brl_ha":cell(r,h),"brl_sc60kg":cell(r,s)},
                **meta,"costs":values}
    except Review as e:
        result={"sheet":name,"status":"review","reason":str(e)}
        if e.details is not None:
            result["review_details"]=e.details
        return result


def wheat_three_unit_header(rows):
    """Recognize the historical wheat table with B=ha, C=t and D=sack."""
    monetary_rows = []
    for i, row in enumerate(rows[:20]):
        units = [(j, unit) for j, value in enumerate(row) if (unit := cost_header_unit(value))]
        if units:
            monetary_rows.append((i, units))
    if not monetary_rows:
        return None
    r, units = monetary_rows[-1]
    pair = [(1, "hectare"), (2, "tonne")]
    if units != [*pair, (3, "sack_mass_unspecified")] or r == 0:
        return None
    if monetary_rows[:-1] not in ([], [(r - 1, pair)]):
        return None
    row = rows[r]
    if len(row) < 5 or any(not blank(v) for v in row[5:]):
        return None
    labels = [norm(v).strip("()") for v in row]
    if _participation_end_col(rows, r, labels, 3) != 4:
        return None
    previous = rows[r - 1]
    if not (norm(row[0]) == "DISCRIMINACAO" or
            (blank(row[0]) and previous and norm(previous[0]) == "DISCRIMINACAO")):
        return None
    if len(monetary_rows) == 2 and (len(previous) < 4 or not blank(previous[3])):
        return None

    declarations = [[v for v in line[j + 1:] if not blank(v)]
                    for line in rows[:r] for j, label in enumerate(line)
                    if norm(label).rstrip(":") == "UNIDADE DE PRODUTO"]
    if len(declarations) != 1 or len(declarations[0]) != 2:
        return None
    mass, unit = declarations[0]
    if mass != 1000 or norm(unit) != "KG":
        return None
    # D is the exclusive end of the tonne band. Its values are never read.
    return r, 1, 2, 3


def normalize_tonne_sheet(rows, name, source, url, sha, cutoff, primary_status):
    """A distinct local schema; never turn native tonne costs into sack quotes."""
    evidence=header_unit_evidence(rows)
    if norm(name)=="INDICE":
        return {"sheet":name,"status":"index"}
    if not any(x["unit"]=="tonne" for x in evidence):
        return {"sheet":name,"status":"not_applicable"}
    if source not in CROPS:
        return {"sheet":name,"status":"review","reason":"native_crop_layout_not_supported"}
    try:
        need(primary_status!="accepted_local","conflicting_cost_units")
        three_unit = wheat_three_unit_header(rows) if source == "trigo" else None
        r,h,s,end = three_unit or header(rows,"tonne")
        meta=header_metadata(rows,r,source,cutoff,native_tonne=True,sheet_name=name)
        values,issues=collect_cost_layers(rows,r,h,s,end,meta,native_tonne=True)
        if issues:
            return {"sheet":name,"status":"review","reason":issues[0]["reason"],
                    "review_issues":issues}
        return {"sheet":name,"status":"accepted_native_local","source_group":source,
                "source_url":url,"source_sha256":sha,"native_unit":"BRL/t",
                "column_headers":{"brl_ha":cell(r,h),"brl_t":cell(r,s)},
                **({"excluded_sack_header":cell(r,end)} if three_unit else {}),
                **meta,"costs":values}
    except Review as exc:
        result={"sheet":name,"status":"review","reason":str(exc)}
        if exc.details is not None:
            result["review_details"]=exc.details
        return result


def native_tonne_report(source,url,sha,dispositions):
    counts=Counter(d["status"] for d in dispositions)
    summary={"source":source,"url":url,"sha256":sha,"worksheets":len(dispositions),
             "counts":dict(counts),
             "review_reasons":dict(Counter(d["reason"] for d in dispositions if d["status"]=="review"))}
    return {"schema":"agrofinbr-conab-native-tonne-v1","native_audit":summary,
            "worksheets":dispositions,"use":"local only; not a browser cost import"}


def summarize_review_diagnostics(dispositions):
    """Aggregate counts only; never emit raw cell values or residuals to logs."""
    reason_counts = Counter()
    layer_counts = Counter()
    unit_counts = Counter()
    header_counts = Counter()
    magnitude_bands = Counter()
    tolerance_multiples = Counter()
    factor_hints = Counter()
    productivity_patterns = Counter()
    header_rejection_causes = Counter()
    multi_issue_sheets = 0
    cost_review_sheets = 0
    for d in dispositions:
        if d["status"] != "review":
            continue
        issues = d.get("review_issues")
        if issues:
            cost_review_sheets += 1
            multi_issue_sheets += len(issues) > 1
            detail_dicts = []
            for issue in issues:
                reason_counts[issue["reason"]] += 1
                if "layer" in issue:
                    layer_counts[issue["layer"]] += 1
                if "unit" in issue:
                    unit_counts[issue["unit"]] += 1
                if issue.get("details"):
                    detail_dicts.append(issue["details"])
        else:
            reason_counts[d["reason"]] += 1
            detail_dicts = [d["review_details"]] if d.get("review_details") else []
        for details in detail_dicts:
            if "magnitude_band" in details:
                magnitude_bands[details["magnitude_band"]] += 1
            if "tolerance_multiple_band" in details:
                tolerance_multiples[details["tolerance_multiple_band"]] += 1
            if "factor_hint" in details:
                factor_hints[details["factor_hint"]] += 1
            if "pattern" in details:
                productivity_patterns[details["pattern"]] += 1
            for cause in details.get("rejection_causes", ()):
                header_rejection_causes[cause] += 1
        for unit in {x["unit"] for x in d.get("review_details", {}).get("unit_headers", [])}:
            header_counts[unit] += 1
    return {"reason_occurrences": dict(reason_counts),
            "layer_occurrences": dict(layer_counts),
            "unit_occurrences": dict(unit_counts),
            "unverified_header_sheets_by_unit": dict(header_counts),
            "cost_review_sheets": cost_review_sheets,
            "multi_issue_cost_sheets": multi_issue_sheets,
            "reconciliation_magnitude_bands": dict(magnitude_bands),
            "reconciliation_tolerance_multiples": dict(tolerance_multiples),
            "reconciliation_factor_hints": dict(factor_hints),
            "productivity_review_patterns": dict(productivity_patterns),
            "header_rejection_causes": dict(header_rejection_causes)}


def workbook_rows(raw):
    if raw.startswith(bytes.fromhex("d0cf11e0a1b11ae1")):
        import xlrd
        book=xlrd.open_workbook(file_contents=raw,on_demand=True)
        try:
            for n in range(book.nsheets):
                sh=book.sheet_by_index(n)
                if sh.nrows*sh.ncols>12_000_000 or sh.ncols>4096:
                    raise ValueError("Sheet exceeds audit limits")
                rows=[]
                for i in range(sh.nrows):
                    row=[]
                    for c in sh.row(i):
                        if c.ctype==xlrd.XL_CELL_DATE:
                            try:
                                value=xlrd.xldate_as_datetime(c.value,book.datemode)
                            except (ValueError, OverflowError):
                                value=None
                        elif c.ctype==xlrd.XL_CELL_ERROR or c.ctype==xlrd.XL_CELL_BOOLEAN:
                            value="__unsupported_cell_type__"
                        else:
                            value=c.value
                        row.append(value)
                    rows.append(row)
                yield sh.name,rows
                book.unload_sheet(n)
        finally:
            book.release_resources()
    elif raw.startswith(b"PK"):
        from openpyxl import load_workbook
        with zipfile.ZipFile(io.BytesIO(raw)) as archive:
            if sum(x.file_size for x in archive.infolist())>384*1024*1024:
                raise ValueError("Expanded workbook exceeds audit limit")
        book=load_workbook(io.BytesIO(raw),read_only=True,data_only=True)
        try:
            for sh in book.worksheets:
                if sh.max_row*sh.max_column>12_000_000 or sh.max_column>4096:
                    raise ValueError("Sheet exceeds audit limits")
                yield sh.title,[list(row) for row in sh.iter_rows(values_only=True)]
        finally:
            book.close()
    else:
        raise ValueError("Unrecognized workbook")


def audit(source,cutoff,*,include_tonnes=False):
    url=BASE+FILES[source]+"/@@download/file"
    raw=get(url,MAX_FILE)
    sha=hashlib.sha256(raw).hexdigest()
    dispositions=[]
    native=[]
    for name,rows in workbook_rows(raw):
        record=normalize_sheet(rows,name,source,url,sha,cutoff)
        dispositions.append(record)
        if include_tonnes:
            native.append(normalize_tonne_sheet(rows,name,source,url,sha,cutoff,record["status"]))
    counts=Counter(d["status"] for d in dispositions)
    reasons=Counter(d["reason"] for d in dispositions if d["status"]=="review")
    accepted=[d for d in dispositions if d["status"]=="accepted_local"]
    # Retain every record separately; flag identical reference identities for
    # human review instead of silently deduplicating or averaging.
    identity=lambda d:(d["source_group"],d["municipality"],d["uf"],d["harvest"],
                      d["reference_month"],tuple(d["technical_description"]),
                      tuple(d["crop_description"]),tuple(d["calculation_basis"]),tuple(d["report_type"]),
                      d["cultivation_stage"],d["productivity_kg_ha"])
    ids=Counter(identity(d) for d in accepted)
    duplicate_candidates=sum(n for n in ids.values() if n>1)
    result={"source":source,"url":url,"sha256":sha,"worksheets":len(dispositions),
            "counts":dict(counts),"review_reasons":dict(reasons),
            "duplicate_candidate_records":duplicate_candidates,
            "use":"local only; no public redistribution authorized by this script"}
    assert len(dispositions)==sum(counts.values())
    print("COST_NORMALIZATION_SUMMARY",json.dumps(result,ensure_ascii=False),flush=True)
    print("COST_REVIEW_DIAGNOSTICS",json.dumps({"source":source,
          **summarize_review_diagnostics(dispositions)},ensure_ascii=False),flush=True)
    for d in dispositions:
        print("SHEET_DISPOSITION",json.dumps([d["sheet"],d["status"],d.get("reason")],ensure_ascii=False))
    report={"audit":result,"sheets":dispositions}
    if include_tonnes:
        sidecar=native_tonne_report(source,url,sha,native)
        print("NATIVE_TONNE_SUMMARY",json.dumps(sidecar["native_audit"],ensure_ascii=False),flush=True)
        print("NATIVE_TONNE_DIAGNOSTICS",json.dumps({"source":source,
              **summarize_review_diagnostics(native)},ensure_ascii=False),flush=True)
        report["native_tonne_report"]=sidecar
    return report


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("source",choices=FILES)
    p.add_argument("--as-of",default=date.today().isoformat())
    p.add_argument("--output",type=Path,help="New local JSON; no automatic publication")
    p.add_argument("--tonne-output",type=Path,help="Separate native R$/t local JSON (not a browser import)")
    p.add_argument("--confirm-local-use",action="store_true")
    args=p.parse_args()
    cutoff=date.fromisoformat(args.as_of)
    if cutoff>date.today():
        p.error("Future cutoff not permitted")
    destinations=[path for path in (args.output,args.tonne_output) if path is not None]
    if destinations and (not args.confirm_local_use or any(path.exists() or path.is_symlink() for path in destinations)
                         or len({path.resolve() for path in destinations})!=len(destinations)):
        p.error("Use distinct new paths and explicitly confirm local use")
    report=audit(args.source,cutoff,include_tonnes=args.tonne_output is not None)
    sidecar=report.pop("native_tonne_report",None)
    if args.tonne_output:
        with args.tonne_output.open("x",encoding="utf-8") as f:
            json.dump(sidecar,f,ensure_ascii=False,indent=2)
            f.write("\n")
    if args.output:
        with args.output.open("x",encoding="utf-8") as f:
            json.dump(report,f,ensure_ascii=False,indent=2)
            f.write("\n")
