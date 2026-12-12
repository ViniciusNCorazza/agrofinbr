"""Opt-in audit of all state PAM crop pairs, including empty markers, through the Panel."""
from collections import Counter, defaultdict
from dataclasses import asdict
from hashlib import sha256
import json
from pathlib import Path
import subprocess
from unittest.mock import patch

from agrofinbr import regional_benchmark, sidra
from agrofinbr.regional import UF_CODES, _CROPS, _PERENNIALS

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


def audit(table, classification, products, first):
    # One bounded request. Do not distribute the payload or contact SIDRA per pair.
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
                    lines.append(json.dumps(asdict(report), default=str))
    payload = "\n".join(lines).encode()
    print("Derived JSONL SHA-256", sha256(payload).hexdigest())
    subprocess.run(["node", "-e", PANEL], input=payload, cwd=ROOT, check=True, timeout=90)


if __name__ == "__main__":
    audit(1612, 81, _CROPS, 2000)
    audit(1613, 82, _PERENNIALS, 2012)
