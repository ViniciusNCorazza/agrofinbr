"""Compare the Python and JavaScript cost reference cases."""
from dataclasses import asdict
import json
import math
from pathlib import Path
import subprocess
from agrofinbr import (
    comparable_cost_cohort,
    compare_cost_to_price,
    economic_budget,
    filter_cost_references,
    match_cost_prices,
    parse_cost_report,
    portable_cost_reference,
    reference_cost_scenario,
)

root = Path(__file__).resolve().parents[1]
run = subprocess.run(["node", str(root / "tests/test_browser_economics.cjs")],
                     cwd=root, capture_output=True, text=True, timeout=30, check=True)
prefix = "Economic reference: "
result = json.loads(next(line[len(prefix):] for line in run.stdout.splitlines()
                         if line.startswith(prefix)))
expected = asdict(economic_budget(100000, 70000, depreciation=18000,
                                  management_remuneration=12000,
                                  own_fixed_capital_opportunity=18000,
                                  land_opportunity=10000, quantity=10000))
assert set(result) == set(expected)
for key, value in expected.items():
    assert math.isclose(float(value), result[key], rel_tol=1e-12, abs_tol=1e-8), key

# Parity on the exact synthetic Conab cost-reference fixture used in test_browser_economics.cjs.
cost_prefix = "Cost reference parity: "
cost_result = json.loads(next(line[len(cost_prefix):] for line in run.stdout.splitlines()
                              if line.startswith(cost_prefix)))
sha = "a" * 64
url = ("https://www.gov.br/conab/pt-br/atuacao/informacoes-agropecuarias/"
       "custos-de-producao/arquivos-custo-de-producao/agricolas/example.xls/@@download/file")


def _row(sheet, year, ha, city="Carira", tech="Plantio direto"):
    return {
        "sheet": sheet, "status": "accepted_local", "source_group": "milho1",
        "source_url": url, "source_sha256": sha, "municipality": city, "uf": "SE",
        "harvest": f"3ª SAFRA - {year}/{year[2:]}", "reference_month": f"{year}-03",
        "productivity_kg_ha": "6000", "technical_description": [tech],
        "crop_description": ["MILHO"], "calculation_basis": ["Ex-Ant"],
        "report_type": ["Estimado"], "cultivation_stage": None,
        "productivity_basis": "explicit_per_hectare",
        "costs": {
            layer: {
                "brl_ha": str(ha - 1000 * (2 - idx)),
                "brl_sc60kg": str((ha - 1000 * (2 - idx)) / 100),
                "cells": {"brl_ha": "B10", "brl_sc60kg": "C10"},
            }
            for idx, layer in enumerate(("variavel", "operacional", "total"))
        },
    }


cost_payload = {
    "audit": {"source": "milho1", "sha256": sha, "url": url, "worksheets": 5,
              "counts": {"accepted_local": 4, "review": 1, "index": 0}},
    "sheets": [_row("a", "2024", 5000), _row("b", "2025", 6000),
               _row("c", "2025", 7000, "Outro município"),
               _row("d", "2025", 8000, "Carira", "Outro sistema"),
               {"sheet": "e", "status": "review", "reason": "unknown"}],
}
prices = ["agrofinbr-market-v1", [
    ["milho", "Carira - SE", "BRL/sc60kg", "producer", "monthly", "local", [["2024-03-01", "80"], ["2025-03-01", "90"]]],
    ["milho", "SE", "BRL/sc60kg", "producer", "monthly", "local", [["2024-03-01", "100"]]],
    ["milho", "Carira - SE", "BRL/sc60kg", "wholesale", "monthly", "local", [["2024-03-01", "100"]]],
    ["milho", "Carira - SE", "BRL/sc60kg", "producer", "weekly", "local", [["2024-03-01", "100"]]],
    ["milho", "Carira - SE", "BRL/kg", "producer", "monthly", "local", [["2024-03-01", "100"]]],
]]
report = parse_cost_report(json.dumps(cost_payload), as_of="2026-12-09")
assert cost_result["accepted"] == len(report.accepted)
assert cost_result["review"] == report.review_count
ref = report.accepted[0]
assert cost_result["filtered_carira_plantio"] == len(
    filter_cost_references(report.accepted, municipality="Carira", technical="plantio")
)
assert cost_result["cohort"] == len(comparable_cost_cohort(report.accepted, ref))
matched = match_cost_prices(ref, prices, as_of="2026-12-09")
assert len(matched) == 1
assert math.isclose(float(matched[0].price), cost_result["matched_price"], rel_tol=1e-12, abs_tol=1e-8)
assert matched[0].date == cost_result["matched_date"]
cmp = compare_cost_to_price(ref, matched[0], commercial_compatibility_confirmed=True)
assert float(cmp.spread_over_total) == 30.0
py_scen = reference_cost_scenario(ref, 10, 80)
for py_k, js_k in (
    ("quantity_sc60kg", "quantity"), ("revenue", "revenue"),
    ("variable_cost", "variable"), ("operating_cost", "operating"),
    ("total_cost", "total"), ("result_over_variable", "variableResult"),
    ("result_over_operating", "operatingResult"), ("result_over_total", "totalResult"),
    ("break_even_price_brl_sc60kg", "breakEven"),
):
    assert math.isclose(float(getattr(py_scen, py_k)), cost_result["scenario"][js_k], rel_tol=1e-12, abs_tol=1e-8), js_k

exact_payload = json.loads(json.dumps(cost_payload))
exact_payload["sheets"][0]["costs"]["total"]["brl_ha"] = "5000.000"
exact_payload["sheets"][0]["costs"]["total"]["brl_sc60kg"] = "50.000"
exact_payload["sheets"][0]["productivity_kg_ha"] = "6000.000"
exact_payload["sheets"][0]["unknown_private_field"] = "do not export"
exact_ref = parse_cost_report(json.dumps(exact_payload), as_of="2026-12-09").accepted[0]
single_portable = portable_cost_reference(exact_ref)
assert single_portable["sheets"][0]["costs"]["total"]["brl_ha"] == cost_result["portable_total_ha"]
assert single_portable["sheets"][0]["productivity_kg_ha"] == cost_result["portable_productivity"]
print(f"Python/JavaScript economic budget & cost-reference parity: {len(expected)} economic + 16 cost-reference checks agree.")
