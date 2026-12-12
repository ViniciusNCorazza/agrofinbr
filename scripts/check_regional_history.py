"""Opt-in audit of all state PAM crop pairs, including empty markers, through the Panel."""
from collections import defaultdict
from dataclasses import asdict
from hashlib import sha256
import json
from pathlib import Path
import subprocess
from unittest.mock import patch

from agrofinbr import regional_benchmark, sidra
from agrofinbr.regional import UF_CODES, _CROPS

ROOT = Path(__file__).resolve().parents[1]
PANEL = r"""
const fs=require("fs"),vm=require("vm"),ctx={module:{exports:{}},TextEncoder};
const html=fs.readFileSync("docs/painel.html","utf8");
vm.runInNewContext(html.match(/<script>([\s\S]*?)<\/script>/)[1],ctx);
const lines=fs.readFileSync(0,"utf8").trim().split("\n");
for(const line of lines)ctx.module.exports.parseReport(line);
console.log(lines.length,"regional reports accepted by the dashboard");
"""


def main():
    # One bounded request. Do not distribute the payload or contact SIDRA per pair.
    query = "t/1612/n3/all/v/216,214,215/p/2000-2025/c81/" + ",".join(_CROPS.values())
    records = sidra(query, timeout=90)
    print(query, len(records), "rows,", sum(r.value is None for r in records), "markers")
    grouped = defaultdict(list)
    for row in records:
        f = row.fields
        grouped[f["D1C"], f["D4C"], int(f["D3C"])].append(row)
    assert len(records) == len(UF_CODES) * len(_CROPS) * 26 * 3
    lines = []
    with patch("agrofinbr.regional.sidra") as lookup:
        for name, code in _CROPS.items():
            for state in sorted(UF_CODES):
                for year in range(2001, 2026):
                    lookup.return_value = grouped[state, code, year - 1] + grouped[state, code, year]
                    report = regional_benchmark(name, state, year)
                    lines.append(json.dumps(asdict(report), default=str))
    payload = "\n".join(lines).encode()
    print("Derived JSONL SHA-256", sha256(payload).hexdigest())
    subprocess.run(["node", "-e", PANEL], input=payload, cwd=ROOT, check=True, timeout=90)


if __name__ == "__main__":
    main()
