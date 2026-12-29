"""Inspect local Conab dairy estimates. The review report is not a planner import."""
import argparse
import hashlib
import json
import re
from collections import Counter, defaultdict
from datetime import date
from decimal import Decimal
from pathlib import Path

from inspect_conab_costs import MAX_FILE
from normalize_conab_costs import LAYER, Review, cell, date_month, need, norm, number, workbook_rows


# One-based source rows in the Conab dairy schedule. Totals are checked
# independently in each monetary column, before any cross-column comparison.
SUMS = {32: range(12, 32), 35: (34,), 36: (32, 35), 42: range(38, 42),
        47: range(44, 47), 48: (42, 47), 49: (36, 48), 53: (51, 52), 54: (49, 53)}
TOTAL_LABELS = {32: "TOTAL DAS DESPESAS DE CUSTEIO", 35: "TOTAL DAS DESPESAS FINANCEIRAS",
                36: "CUSTO VARIAVEL", 42: "TOTAL DE DEPRECIACOES", 47: "TOTAL DE OUTROS CUSTOS FIXOS",
                48: "CUSTO FIXO", 49: "CUSTO OPERACIONAL", 53: "TOTAL DE RENDA DE FATORES", 54: "CUSTO TOTAL"}
ITEMS = (*range(12, 32), 34, *range(38, 42), *range(44, 47), 51, 52)


def reconcile(rows, daily, offset=0):
    """Test the item-level allocation model without presupposing a calendar."""
    try:
        need(len(rows) >= 54 + offset and all(len(row) >= 3 for row in rows[11+offset:54+offset]), "unknown_schedule")
        for i, label in TOTAL_LABELS.items():
            need(norm(rows[i-1+offset][0]).split("(")[0].strip() == label, "unknown_schedule")
        for i, label in [(23, "MATERIAL DE ORDENHA"), (24, "TRANSPORTE DO LEITE"),
                         (25, "ENERGIA E COMBUSTIVEL"), (13, "SERVICOS ESPECIALIZADOS")]:
            need(norm(rows[i-1+offset][0]) == label, "unknown_allocation_item")
        costs = {i: (number(rows[i-1+offset][1]), number(rows[i-1+offset][2])) for i in (*ITEMS, *SUMS)}
        for i, parts in SUMS.items():
            for col in (0, 1):
                residual = abs(costs[i][col] - sum(costs[j][col] for j in parts))
                need(residual <= (Decimal("0.005") if col == 0 else Decimal("0.00000001")),
                     "subtotal_mismatch_" + cell(i-1+offset, col+1))
        # A positive transport charge anchors direct milk costs. If transport
        # is zero, test the direct milking-material hypothesis instead.
        anchor = next((i for i in (24, 23) if all(costs[i])), None)
        # Energy is direct in some Conab panels. Use it in the absence
        # of transport only when its own quotient confirms the daily volume
        # over 365 days and milking material supplies no such quotient.
        if costs[24] == (0, 0) and all(costs[25]):
            energy_days = costs[25][0] / costs[25][1] / daily
            if abs(energy_days - 365) <= Decimal("0.00000001"):
                if anchor is None or costs[anchor][0] / costs[anchor][1] / daily > Decimal("366.00000001"):
                    anchor = 25
        shared = next((i for i in (13, 12, 14, 17, 18) if all(costs[i])), None)
        if not anchor and shared:
            # A calendar scenario is all that a single cost ratio supports.
            annual_volume = daily * 365
            fraction = costs[shared][1] * annual_volume / costs[shared][0]
            if 0 < fraction <= 1 and all(abs(costs[i][0] * fraction / annual_volume - costs[i][1])
                                         <= Decimal("0.00000001") for i in ITEMS):
                return {"status": "review", "reason": "missing_positive_allocation_anchor",
                        "uniform_ratio_scenario": {"assumed_days": 365, "annual_litres": str(annual_volume),
                                                   "common_fraction": str(fraction)}}
        need(anchor and shared, "missing_positive_allocation_anchor")
        volume = costs[anchor][0] / costs[anchor][1]
        share = costs[shared][1] * volume / costs[shared][0]
        need(0 < share <= Decimal("1.0000000001"), "unverified_allocation_fraction")
        treatments = {}
        for i in ITEMS:
            annual, unit = costs[i]
            def matches(factor):
                return abs(annual * factor / volume - unit) <= Decimal("0.00000001")
            if i in (23, 25):
                direct, allocated = matches(1), matches(share)
                need(direct or allocated, f"allocation_mismatch_C{i+offset}")
                treatments[i] = "indeterminate"
                if direct != allocated:
                    treatments[i] = "direct" if direct else "allocated"
            else:
                need(matches(1 if i == 24 else share), f"allocation_mismatch_C{i+offset}")
        days = volume / daily
        # With a single ratio, rescaling volume and allocation together
        # reproduces every cost. Subtotal agreement cannot identify either.
        uniform = all(abs(costs[i][0] / volume - costs[i][1]) <= Decimal("0.00000001") for i in ITEMS)
        exceeds_year = days > Decimal("366.00000001")
        if uniform or exceeds_year:
            diagnostic = {"status": "review",
                          "reason": "implied_days_exceed_year" if exceeds_year else "uniform_ratio_only",
                          "days_equivalent": str(days), "direct_item_cell_ratio": f"B{anchor+offset}/C{anchor+offset}",
                          "litres_if_item_fully_allocated": str(volume)}
            if uniform:
                hypothetical_volume = daily * 365
                diagnostic["uniform_ratio_scenario"] = {
                    "assumed_days": 365, "annual_litres": str(hypothetical_volume),
                    "common_fraction": str(hypothetical_volume / volume),
                    "positive_items": sum(all(costs[i]) for i in ITEMS)}
            return diagnostic
        return {"status": "numerically_reconciled", "annual_litres_implied": str(volume),
                "days_equivalent": str(days), "shared_cost_fraction": str(share),
                "volume_anchor": f"B{anchor+offset}/C{anchor+offset}", "shared_anchor": f"C{shared+offset}/B{shared+offset}",
                "energy_treatment": treatments[25], "milking_material_treatment": treatments[23]}
    except Review as exc:
        return {"status": "review", "reason": str(exc)}


def index_profiles(rows):
    entries = []
    header = ["TIPO DE EMPREENDIMENTO", "MUNICIPIO", "UF", "PERIODO"]
    for i, row in enumerate(rows):
        if [norm(v) for v in row if norm(v)] != header:
            continue
        cols = [j for j, v in enumerate(row) if norm(v)]
        for j, values in enumerate(rows[i+1:], i+1):
            if len(values) <= max(cols):
                continue
            profile, city, uf, period = (values[k] for k in cols)
            # Starred classifications can change during the listed interval.
            if norm(profile) not in ("AGRICULTURA FAMILIAR", "AGRICULTURA EMPRESARIAL"):
                continue
            years = re.fullmatch(r"(\d{4})(?:\.0| [aA] (\d{4}))?", str(period).strip())
            if years:
                entries.append((norm(city), norm(uf), int(years[1]), int(years[2] or years[1]),
                                profile, cell(j, cols[0])))
    return entries


def city_key(city, uf):
    """Only full state suffixes and verified variants from the dairy inventory."""
    city = re.sub(rf"(?:\s*-\s*{uf}|\s+\({uf}\))$", "", norm(city))
    aliases = {
        ("PR", "M. CANDIDO RONDON"): "MARECHAL CANDIDO RONDON",
        ("SC", "S. MIGUEL DO OESTE"): "SAO MIGUEL DO OESTE",
        ("SP", "S. J. R. PRETO"): "SAO JOSE DO RIO PRETO",
        ("RO", "OURO PRETO D OESTE"): "OURO PRETO DO OESTE",
    }
    return aliases.get((uf, city), city)


def check_identity(record, city, uf, rows, offset):
    # Sheet labels can contradict the header even when the price month is absent.
    match = re.fullmatch(r"(.+)-([A-Z]{2})-(\d{4})", norm(record["sheet"]))
    if not match:
        match = re.fullmatch(r"([A-Z]{2})-(.+)-(\d{4})", norm(record["sheet"]))
        if not match:
            return
        state, town, year = match.groups()
    else:
        town, state, year = match.groups()
    flags = []
    if state != uf:
        flags.append("state_conflict")
    if city_key(town, state) != city_key(city, uf):
        if city_key(city, uf) == city_key(town, state) + " FAMILIAR":
            flags.append("municipality_qualifier")
        else:
            flags.append("municipality_conflict")
    if not offset and re.fullmatch(r"\d{4}(?:\.0)?", str(rows[2][0])) and int(float(rows[2][0])) != int(year):
        flags.append("year_conflict")
    if flags:
        record.update(identity_flags=flags, header_municipality=city, header_uf=uf,
                      municipality_cell=cell(3+offset, 0), uf_cell=cell(4+offset, 0))


def inspect_workbook(raw, cutoff):
    profiles = [entry for name, rows in workbook_rows(raw) if norm(name) == "INDICE"
                for entry in index_profiles(rows)]
    sheets = []
    groups = defaultdict(list)
    for name, rows in workbook_rows(raw):
        report = inspect_sheet(name, rows, cutoff, profiles)
        sheets.append(report)
        if "reference_month" not in report:
            continue
        uf = report["uf"]
        key = (uf, city_key(report["municipality"], uf), report["reference_month"])
        # Fingerprint only columns A:C. Trailing worksheet formatting can differ.
        digest = hashlib.sha256()
        for row in rows:
            digest.update(json.dumps(row[:3], default=str).encode() + b"\n")
        groups[key].append((report, digest.digest()))
    for group in groups.values():
        if len(group) < 2:
            continue
        counts = Counter(digest for _, digest in group)
        for report, digest in group:
            flags = report.setdefault("identity_flags", [])
            flags.append("same_location_month")
            if counts[digest] > 1:
                flags.append("duplicate_columns_abc")
            report.pop("enterprise_type", None)
            report.pop("enterprise_evidence", None)
    return sheets


def inspect_sheet(name, rows, cutoff, profiles=()):
    record = {"sheet": name, "status": "review"}
    if norm(name) == "INDICE":
        return {"sheet": name, "status": "index"}
    try:
        need(len(rows) >= 10 and all(len(row) >= 1 for row in rows[:10]), "unknown_layout")
        title = re.fullmatch(r"CUSTO DE PRODUCAO ESTIMADO(?: - (AGRICULTURA FAMILIAR|AGRICULTURA EMPRESARIAL))?", norm(rows[0][0]))
        product = re.fullmatch(r"(?:LEITE|PRODUTO: LEITE BOVINO|PRODUTO AGROPECUARIO: LEITE CRU BOVINO)(?: - (AGRICULTURA FAMILIAR|AGRICULTURA EMPRESARIAL))?", norm(rows[1][0]))
        need(title and product,
             "unknown_product_or_method")
        # Some editions omit the standalone year before the municipality.
        offset = -1 if norm(rows[2][0]).startswith("MUNICIPIO:") else 0
        municipality = re.fullmatch(r"MUNICIPIO:\s*(.+)", norm(rows[3+offset][0]))
        uf_text = {"UF: CEARA": "UF: CE", "UF: PARANA": "UF: PR", "UF: MINAS GERAIS": "UF: MG"}.get(norm(rows[4+offset][0]), norm(rows[4+offset][0]))
        uf = re.fullmatch(r"UF:\s*([A-Z]{2})", uf_text)
        need(municipality and uf, "unknown_location")
        city = municipality[1].removesuffix(" - " + uf[1])
        check_identity(record, city, uf[1], rows, offset)
        need(len(rows[5+offset]) >= 2 and norm(rows[5+offset][0]) == "A PRECOS DE:", "unknown_reference_month")
        month = date_month(rows[5+offset][1], cutoff)
        need(len(rows[6+offset]) >= 3 and norm(rows[6+offset][0]) in ("PRODUCAO DE LEITE", "PRODUCAO DE LEITE:")
             and norm(rows[6+offset][2]) in ("L/DIA", "LITROS DE LEITE CRU/DIA"), "unknown_production_basis")
        daily = number(rows[6+offset][1])
        need(daily > 0, "missing_daily_volume")
        headings = [[norm(v) for v in row[1:3]] for row in rows[7+offset:10+offset]]
        if headings[:2] == [["ATIVIDADE", "LEITE"], ["LEITEIRA", ""]] and headings[2] in (
                ["R$", "R$/L"], ["R$/L", "R$/L"]):
            record.update(reason="unknown_cost_columns", municipality=city, uf=uf[1],
                          reference_month=month, litres_day=str(daily),
                          activity_unit_label=rows[9+offset][1], milk_unit_label=rows[9+offset][2],
                          activity_unit_cell=cell(9+offset, 1), milk_unit_cell=cell(9+offset, 2),
                          if_activity_column_is_annual=reconcile(rows, daily, offset))
            return record
        need(headings == [["ATIVIDADE", "LEITE"], ["LEITEIRA", ""], ["R$/ANO", "R$/L"]],
             "unknown_cost_columns")
        costs = {}
        for index, row in enumerate(rows[10+offset:], 10+offset):
            label = norm(row[0]).split("(")[0].strip() if row else ""
            if label in LAYER.values():
                need(len(row) >= 3 and label not in costs, "ambiguous_cost_layer")
                costs[label] = {"activity_brl_year": str(number(row[1])), "milk_brl_l": str(number(row[2])),
                                "annual_cell": cell(index, 1), "per_litre_cell": cell(index, 2)}
        need(len(costs) == len(LAYER), "missing_cost_layer")
        record.update(municipality=city, uf=uf[1], reference_month=month,
                      litres_day=str(daily), volume_cell=cell(6+offset, 1), reported_costs=costs,
                      reason="annual_volume_and_milk_cost_allocation_unverified")
        result = reconcile(rows, daily, offset)
        record["reconciliation"] = result
        if result["status"] == "numerically_reconciled":
            record["reason"] = "numerically_reconciled_review"
        year = int(month[:4])
        candidates = [(norm(profile), "Índice!" + ref) for indexed_city, state, start, end, profile, ref in profiles
                      if state == uf[1] and start <= year <= end
                      and city_key(indexed_city, state) == city_key(city, state)]
        candidates.extend((value, ref) for value, ref in [(title[1], "A1"), (product[1], "A2")] if value)
        if not record.get("identity_flags") and len({profile for profile, _ in candidates}) == 1:
            record["enterprise_type"] = candidates[0][0]
            record["enterprise_evidence"] = [ref for _, ref in candidates]
    except Review as exc:
        record["reason"] = str(exc)
    return record


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("workbook", type=Path)
    parser.add_argument("--output", type=Path, help="New local review file containing source values")
    args = parser.parse_args()
    with args.workbook.open("rb") as stream:
        raw = stream.read(MAX_FILE + 1)
    if not raw or len(raw) > MAX_FILE:
        parser.error("Empty or oversized workbook")
    cutoff = date.today()
    sheets = inspect_workbook(raw, cutoff)
    summary = {"file": args.workbook.name, "sha256": hashlib.sha256(raw).hexdigest(),
               "as_of": cutoff.isoformat(), "worksheets": len(sheets),
               "identity_alerts": dict(Counter(f for s in sheets for f in s.get("identity_flags", []))),
               "dispositions": dict(Counter(s.get("reason", s["status"]) for s in sheets))}
    if args.output:
        with args.output.open("x", encoding="utf-8") as output:
            json.dump({"audit": summary, "sheets": sheets}, output, ensure_ascii=False, indent=2)
    print(json.dumps(summary, ensure_ascii=False))


if __name__ == "__main__":
    main()
