"""Inspect local Conab dairy estimates. The review report is not a planner import."""
import argparse
import hashlib
import json
import re
from collections import Counter
from datetime import date
from pathlib import Path

from inspect_conab_costs import MAX_FILE
from normalize_conab_costs import LAYER, Review, cell, date_month, need, norm, number, workbook_rows


def inspect_sheet(name, rows, cutoff):
    record = {"sheet": name, "status": "review"}
    if norm(name) == "INDICE":
        return {"sheet": name, "status": "index"}
    try:
        need(len(rows) >= 10 and all(len(row) >= 1 for row in rows[:10]), "unknown_layout")
        need(norm(rows[0][0]) == "CUSTO DE PRODUCAO ESTIMADO" and norm(rows[1][0]) == "LEITE",
             "unknown_product_or_method")
        municipality = re.fullmatch(r"MUNICIPIO:\s*(.+)", norm(rows[3][0]))
        uf = re.fullmatch(r"UF:\s*([A-Z]{2})", norm(rows[4][0]))
        need(municipality and uf, "unknown_location")
        need(len(rows[5]) >= 2 and norm(rows[5][0]) == "A PRECOS DE:", "unknown_reference_month")
        month = date_month(rows[5][1], cutoff)
        need(len(rows[6]) >= 3 and norm(rows[6][0]) == "PRODUCAO DE LEITE"
             and norm(rows[6][2]) == "L/DIA", "unknown_production_basis")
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
    sheets = [inspect_sheet(name, rows, cutoff) for name, rows in workbook_rows(raw)]
    summary = {"file": args.workbook.name, "sha256": hashlib.sha256(raw).hexdigest(),
               "as_of": cutoff.isoformat(), "worksheets": len(sheets),
               "dispositions": dict(Counter(s.get("reason", s["status"]) for s in sheets))}
    if args.output:
        with args.output.open("x", encoding="utf-8") as output:
            json.dump({"audit": summary, "sheets": sheets}, output, ensure_ascii=False, indent=2)
    print(json.dumps(summary, ensure_ascii=False))


if __name__ == "__main__":
    main()
