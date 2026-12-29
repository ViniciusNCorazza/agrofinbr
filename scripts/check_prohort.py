"""Check the reviewed local Prohort CSV against Mercado and its nominal exports.

Run with PYTHONPATH=src python scripts/check_prohort.py ORIGINAL.csv.
Requires Node.js. No network, output files or individual prices in the log.
"""
import argparse
from collections import defaultdict
import csv
from datetime import datetime
from decimal import Decimal
from hashlib import sha256
import io
import json
from pathlib import Path
import subprocess

from agrofinbr import normalized_market_csv
from agrofinbr.market import MAX_BYTES


ROOT = Path(__file__).resolve().parents[1]
SHA256 = "ed4713f73ecd323f9fdf1137a6dadef0df4f23e136d82c17d712adc1b9f415a2"
AS_OF = "2026-12-14"
PRODUCTS = {
    "ABACATE": "abacate", "BANANA-NANICA": "banana_nanica", "BETERRABA": "beterraba",
    "CEBOLA": "cebola", "CENOURA": "cenoura", "CHUCHU": "chuchu", "COUVE-FLOR": "couve_flor",
    "LARANJA PERA": "laranja_generica", "MANDIOCA / AIPIM": "mandioca",
    "REPOLHO": "repolho", "TOMATE": "tomate",
}
UNITS = {"KG": "BRL/kg", "UND": "BRL/un", "DZ": "BRL/dz"}

MODEL = r"""
const fs = require("node:fs"), vm = require("node:vm");
const html = fs.readFileSync("docs/mercado.html", "utf8");
const context = {module: {exports: {}}, TextEncoder};
vm.runInNewContext(html.match(/<script>([\s\S]*?)<\/script>/)[1], context);
const {parseProhort, nominalSeriesCSV} = context.module.exports;
const groups = parseProhort(fs.readFileSync(0, "utf8"), process.argv[1]);
for (const [key, series] of groups) {
  for (const s of series) {
    const meta = [s.product, s.market, s.unit, s.kind, s.frequency, s.source];
    const points = s.points.map(p => [p.date, p.value]);
    console.log(JSON.stringify([key, s.prohort, meta, points, nominalSeriesCSV(s)]));
  }
}
"""


def check(raw):
    if sha256(raw).hexdigest() != SHA256:
        raise ValueError("Expected the original daily CSV ending on 2026-12-14. Review other editions separately.")
    expected = defaultdict(list)
    rows = csv.reader(io.StringIO(raw.decode("utf-8-sig")), delimiter=";", strict=True)
    next(rows)  # Header verified by the file hash.
    for city, ibge, uf, site, name, unit, date, price in rows:
        day = datetime.strptime(date, "%Y/%m/%d 00:00:00.000").date().isoformat()
        expected[name, site, city, ibge, uf, UNITS[unit]].append((day, Decimal(price.replace(",", "."))))

    result = subprocess.run(["node", "-e", MODEL, AS_OF], cwd=ROOT, input=raw,
                            capture_output=True, timeout=60, check=True)
    count = len(expected)
    groups = set()
    total = 0
    for line in result.stdout.splitlines():
        key, origin, meta, points, exported = json.loads(line, parse_float=Decimal)
        name, site, city, ibge, uf = (origin[k] for k in ("name", "site", "city", "ibge", "uf"))
        unit = meta[2]
        source = expected.pop((name, site, city, ibge, uf, unit), None)
        if not source or key != PRODUCTS.get(name, "ceasa:" + name):
            raise ValueError(f"Unexpected classification, territory, unit or repeated series for {name} / {site}")
        groups.add(key)
        market = f"Conab Prohort / {name} / {site} / {uf} {ibge}"
        wanted = [PRODUCTS.get(name, "outro"), market, unit, "wholesale", "daily", "local"]
        source.sort()
        if meta != wanted or [tuple(p) for p in points] != source:
            raise ValueError(f"Mercado differs from the original for {market}")
        [row] = normalized_market_csv(exported, as_of=AS_OF)[1]
        if row[:6] != wanted or [(day, Decimal(v)) for day, v in row[6]] != source:
            raise ValueError(f"Nominal CSV differs from the original for {market}")
        total += len(points)
    if expected or (len(groups), count, total) != (48, 1464, 15818):
        raise ValueError("Incomplete product, market or date coverage.")
    print(f"Prohort and nominal CSV verified for {len(groups)} products, {count} series, {total} observations.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("csv", type=Path)
    args = parser.parse_args()
    with args.csv.open("rb") as stream:
        check(stream.read(MAX_BYTES + 1))
