"""Opt-in audit of all state PAM crop pairs, including empty markers, through the Panel."""
from collections import Counter, defaultdict
from dataclasses import asdict
from fractions import Fraction
from hashlib import sha256
import json
from pathlib import Path
import subprocess
from unittest.mock import patch

from agrofinbr import regional_benchmark, sidra
from agrofinbr.regional import UF_CODES, _CROPS, _PERENNIALS, _first_crop_year

ROOT = Path(__file__).resolve().parents[1]
PANEL = r"""
const fs=require("fs"),vm=require("vm"),ctx={module:{exports:{}},TextEncoder};
const html=fs.readFileSync("docs/painel.html","utf8");
vm.runInNewContext(html.match(/<script>([\s\S]*?)<\/script>/)[1],ctx);
const lines=fs.readFileSync(0,"utf8").trim().split("\n");
for(const line of lines)ctx.module.exports.parseReport(line);
console.log(lines.length,"regional reports accepted by the dashboard");
"""


def coffee_differences(records):
    """Report, without imputing or overriding any published value."""
    groups = defaultdict(dict)
    coffee = tuple(_PERENNIALS[k] for k in ("coffee", "arabica", "canephora"))
    for r in records:
        f = r.fields
        if f["D4C"] in coffee and r.value is not None:
            groups[f["D1C"], f["D3C"], f["D2C"]][f["D4C"]] = r.value
    counts = defaultdict(Counter)
    for (_, _, variable), values in groups.items():
        if len(values) == 3:
            total, arabica, canephora = (values[k] for k in coffee)
            counts[variable][total - arabica - canephora] += 1
    for variable, deltas in sorted(counts.items()):
        print("Coffee total minus both species, source units", variable, sorted(deltas.items()))


def verify_indicators(report, records):
    """Rebuild both columns and changes directly from SIDRA, with rational arithmetic."""
    def divide(n, d):
        return n / d if n is not None and d else None

    def compare(value, expected):
        if expected is None:
            assert value is None
        else:
            # Decimal division in the package rounds to 40 significant digits.
            assert abs(Fraction(value) - expected) <= max(Fraction(1), abs(expected)) / 10**34

    columns = []
    for year in (report.previous_year, report.current_year):
        data = {r.fields["D2C"]: Fraction(r.value) if r.value is not None else None
                for r in records if r.fields["D3C"] == str(year)}
        area, tonnes, thousands = data["216"], data["214"], data["215"]
        reais = None if thousands is None else 1000 * thousands
        kg = None if tonnes is None else 1000 * tonnes
        columns.append({
            "harvested_area_ha": area, "production_tonnes": tonnes,
            "production_value_brl": reais, "yield_kg_per_ha": divide(kg, area),
            "implied_value_brl_per_tonne": divide(reais, tonnes),
            "production_value_brl_per_ha": divide(reais, area),
        })
    assert {i.metric for i in report.indicators} == set(columns[0])
    for indicator in report.indicators:
        old, new = (col[indicator.metric] for col in columns)
        compare(indicator.previous_value, old)
        compare(indicator.current_value, new)
        ratio = divide(new, old)
        compare(indicator.change_pct, None if ratio is None else 100 * (ratio - 1))


def audit(table, classification, products):
    # Bound downloads without crossing unit changes or contacting SIDRA per pair.
    groups = defaultdict(list)
    for name, code in products.items():
        groups[_first_crop_year(name)].append((name, code))
    for first, items in sorted(groups.items()):
        for start in range(0, len(items), 10):
            audit_batch(table, classification, dict(items[start:start+10]), first)


def audit_batch(table, classification, products, first):
    query = f"t/{table}/n3/all/v/216,214,215/p/{first}-2025/c{classification}/" + ",".join(products.values())
    records = sidra(query, timeout=90)
    print(query, len(records), "rows,", sum(r.value is None for r in records), "markers")
    grouped = defaultdict(list)
    for row in records:
        f = row.fields
        grouped[f["D1C"], f["D4C"], int(f["D3C"])].append(row)
    assert len(records) == len(UF_CODES) * len(products) * (2026 - first) * 3
    if table == 1613:
        coffee_differences(records)
    lines = []
    with patch("agrofinbr.regional.sidra") as lookup:
        for name, code in products.items():
            for state in sorted(UF_CODES):
                for year in range(first + 1, 2026):
                    lookup.return_value = grouped[state, code, year - 1] + grouped[state, code, year]
                    report = regional_benchmark(name, state, year)
                    verify_indicators(report, lookup.return_value)
                    lines.append(json.dumps(asdict(report), default=str))
    payload = "\n".join(lines).encode()
    print("Derived JSONL SHA-256", sha256(payload).hexdigest())
    subprocess.run(["node", "-e", PANEL], input=payload, cwd=ROOT, check=True, timeout=90)


if __name__ == "__main__":
    audit(1612, 81, _CROPS)
    audit(1613, 82, _PERENNIALS)
