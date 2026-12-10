"""Inspect local Conab dairy estimates. The review report is not a planner import."""
import argparse
import hashlib
import json
import re
from collections import Counter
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


def reconcile(rows, daily):
    """Test the item-level allocation model without presupposing a calendar."""
    try:
        need(len(rows) >= 54 and all(len(row) >= 3 for row in rows[11:54]), "unknown_schedule")
        for i, label in TOTAL_LABELS.items():
            need(norm(rows[i-1][0]).split("(")[0].strip() == label, "unknown_schedule")
        for i, label in [(23, "MATERIAL DE ORDENHA"), (24, "TRANSPORTE DO LEITE"),
                         (25, "ENERGIA E COMBUSTIVEL"), (13, "SERVICOS ESPECIALIZADOS")]:
            need(norm(rows[i-1][0]) == label, "unknown_allocation_item")
        costs = {i: (number(rows[i-1][1]), number(rows[i-1][2])) for i in (*ITEMS, *SUMS)}
        for i, parts in SUMS.items():
            for col in (0, 1):
                residual = abs(costs[i][col] - sum(costs[j][col] for j in parts))
                need(residual <= (Decimal("0.005") if col == 0 else Decimal("0.00000001")),
                     "subtotal_mismatch_" + cell(i-1, col+1))
        # Use a strictly positive milk-specific item and a distinct shared
        # item. Then check every remaining item against those two parameters.
        anchor = next((i for i in (23, 24) if all(costs[i])), None)
        shared = next((i for i in (13, 12, 14, 17, 18) if all(costs[i])), None)
        need(anchor and shared, "missing_positive_allocation_anchor")
        volume = costs[anchor][0] / costs[anchor][1]
        share = costs[shared][1] * volume / costs[shared][0]
        need(0 < share <= Decimal("1.0000000001"), "unverified_allocation_fraction")
        energy = "indeterminate"
        for i in ITEMS:
            annual, unit = costs[i]
            def matches(factor):
                return abs(annual * factor / volume - unit) <= Decimal("0.00000001")
            if i == 25:
                direct, allocated = matches(1), matches(share)
                need(direct or allocated, "allocation_mismatch_C25")
                if direct != allocated:
                    energy = "direct" if direct else "allocated"
            else:
                need(matches(1 if i in (23, 24) else share), f"allocation_mismatch_C{i}")
        days = volume / daily
        if days > Decimal("366.00000001"):
            return {"status": "review", "reason": "implied_days_exceed_year", "days_equivalent": str(days)}
        return {"status": "numerically_reconciled", "annual_litres_implied": str(volume),
                "days_equivalent": str(days), "shared_cost_fraction": str(share),
                "volume_anchor": f"B{anchor}/C{anchor}", "shared_anchor": f"C{shared}/B{shared}",
                "energy_treatment": energy}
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
        municipality = re.fullmatch(r"MUNICIPIO:\s*(.+)", norm(rows[3][0]))
        uf_text = {"UF: CEARA": "UF: CE", "UF: PARANA": "UF: PR"}.get(norm(rows[4][0]), norm(rows[4][0]))
        uf = re.fullmatch(r"UF:\s*([A-Z]{2})", uf_text)
        need(municipality and uf, "unknown_location")
        need(len(rows[5]) >= 2 and norm(rows[5][0]) == "A PRECOS DE:", "unknown_reference_month")
        month = date_month(rows[5][1], cutoff)
        need(len(rows[6]) >= 3 and norm(rows[6][0]) == "PRODUCAO DE LEITE"
             and norm(rows[6][2]) in ("L/DIA", "LITROS DE LEITE CRU/DIA"), "unknown_production_basis")
        daily = number(rows[6][1])
        need(daily > 0, "missing_daily_volume")
        headings = [[norm(v) for v in row[1:3]] for row in rows[7:10]]
        need(headings == [["ATIVIDADE", "LEITE"], ["LEITEIRA", ""], ["R$/ANO", "R$/L"]],
             "unknown_cost_columns")
        costs = {}
        for index, row in enumerate(rows[10:], 10):
            label = norm(row[0]).split("(")[0].strip() if row else ""
            if label in LAYER.values():
                need(len(row) >= 3 and label not in costs, "ambiguous_cost_layer")
                costs[label] = {"activity_brl_year": str(number(row[1])), "milk_brl_l": str(number(row[2])),
                                "annual_cell": cell(index, 1), "per_litre_cell": cell(index, 2)}
        need(len(costs) == len(LAYER), "missing_cost_layer")
        record.update(municipality=municipality[1], uf=uf[1], reference_month=month,
                      litres_day=str(daily), volume_cell="B7", reported_costs=costs,
                      reason="annual_volume_and_milk_cost_allocation_unverified")
        result = reconcile(rows, daily)
        record["reconciliation"] = result
        if result["status"] == "numerically_reconciled":
            record["reason"] = "numerically_reconciled_review"
        year = int(month[:4])
        candidates = [(norm(profile), "Índice!" + ref) for city, state, start, end, profile, ref in profiles
                      if city == municipality[1] and state == uf[1] and start <= year <= end]
        candidates.extend((value, ref) for value, ref in [(title[1], "A1"), (product[1], "A2")] if value)
        if len({profile for profile, _ in candidates}) == 1:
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
    profiles = [entry for name, rows in workbook_rows(raw) if norm(name) == "INDICE"
                for entry in index_profiles(rows)]
    sheets = [inspect_sheet(name, rows, cutoff, profiles) for name, rows in workbook_rows(raw)]
    summary = {"file": args.workbook.name, "sha256": hashlib.sha256(raw).hexdigest(),
               "as_of": cutoff.isoformat(), "worksheets": len(sheets),
               "dispositions": dict(Counter(s.get("reason", s["status"]) for s in sheets))}
    if args.output:
        with args.output.open("x", encoding="utf-8") as output:
            json.dump({"audit": summary, "sheets": sheets}, output, ensure_ascii=False, indent=2)
    print(json.dumps(summary, ensure_ascii=False))


if __name__ == "__main__":
    main()
