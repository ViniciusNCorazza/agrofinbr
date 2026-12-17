"""Check the reviewed DERAL files locally with xlrd and Mercado's Node model.

PYTHONPATH=src python scripts/check_deral_xls.py sh95atacado.xls pmva.xls pmrp.xls
Requires xlrd 2.x and Node.js with File support.
No downloads, output files or individual prices in the log.
"""
import argparse
from base64 import b64encode
from calendar import monthrange
from datetime import date
from decimal import Decimal
from hashlib import sha256
import json
from pathlib import Path
import subprocess

from agrofinbr import normalized_market_csv


ROOT = Path(__file__).resolve().parents[1]
AS_OF = "2026-12-15"
EDITIONS = {
    "sh95atacado.xls": "4d09a4d0831e655d15283483202c237ac6a77471a853fc01160a8737fa57bccd",
    "pmva.xls": "deb6b1ba3d1ab2259634b2b3af4ff7cd101205762dad22b62c5f58928f6b2dd2",
    "pmrp.xls": "c88775c4217af9e7317040193a4468dff35517d59e1c3b32222fc236a3f7b1a5",
}
MONTHS = "JAN FEV MAR ABR MAI JUN JUL AGO SET OUT NOV DEZ".split()
WHOLESALE = {
    7: "batata_lisa", 11: "cebola", 17: "farelo_soja",
    27: "tomate", 40: "ovo_grande", 41: "ovo_medio",
}
PRODUCER = {
    5: "amendoim", 7: "cafe_beneficiado", 8: "cafe_coco", 14: "aveia", 16: "centeio",
    23: "batata_lisa", 25: "beterraba", 26: "cebola", 27: "cenoura", 28: "chuchu",
    29: "couve_flor", 34: "repolho", 35: "tomate", 37: "abacate", 39: "banana_nanica",
    43: "laranja_industria", 44: "laranja_in_natura", 53: "erva_mate", 54: "fumo_estufa",
    55: "fumo_galpao", 59: "boi_magro", 60: "casulo_primeira", 63: "ovo_grande",
    64: "ovo_medio", 66: "vaca_em_pe",
}
HISTORY = {
    "farelo_soja": "FARELO SOJA 48% PROT",
    "ovo_grande": "OVO GRANDE - TIPO 2",
    "ovo_medio": "OVO MÉDIO - TIPO 3",
}
UNITS = {
    "arroba": "@", "cabeca": "cabeca", "kg/renda": "kg_renda", "60 kg": "sc60kg",
    "duzia": "dz", "30 dz": "30dz", "t": "t", "kg": "kg",
    **{f"{n} kg": f"{n}kg" for n in (20, 22, 23, 25, 28, 40.8)},
}


def verified_files(paths):
    files = {}
    for (name, digest), path in zip(EDITIONS.items(), paths, strict=True):
        with path.open("rb") as stream:
            raw = stream.read(2 * 1024 * 1024)
        if sha256(raw).hexdigest() != digest:
            raise ValueError(f"Expected the reviewed edition of {name}. Check file order and SHA-256.")
        files[name] = raw
    return files


def month_end(year, month):
    return date(year, month, monthrange(year, month)[1]).isoformat()


def price(value):
    if not isinstance(value, float) or not value > 0:
        raise ValueError("Expected a positive numeric price.")
    return Decimal(str(value))


def expected_series(files):
    import xlrd

    history, wholesale, producer = (xlrd.open_workbook(file_contents=files[name]) for name in EDITIONS)
    expected = {}
    missing = overlaps = 0
    for book, products, kind in ((wholesale, WHOLESALE, "wholesale"), (producer, PRODUCER, "producer")):
        sheet = book.sheet_by_name("Rav")
        dates = []
        for label in sheet.row_values(1, 3, 16):
            month, year = label.split("/")
            dates.append(month_end(2000 + int(year), MONTHS.index(month) + 1))
        for row, product in products.items():
            name = " ".join(sheet.cell_value(row - 1, 1).split())
            unit = UNITS[sheet.cell_value(row - 1, 2).strip().lower()]
            meta = (product, f"PR / {name} / DERAL", "BRL/" + unit, kind, "monthly", "deral")
            points = {}
            for day, value in zip(dates, sheet.row_values(row - 1, 3, 16), strict=True):
                if value == "-":
                    missing += 1
                else:
                    points[day] = price(value)
            if kind == "wholesale" and product in HISTORY:
                old = history.sheet_by_name(HISTORY[product])
                if UNITS[old.cell_value(5, 13).strip().lower()] != unit or old.row_values(7, 2, 14) != MONTHS:
                    raise ValueError(f"Unexpected historical unit or calendar for {name}")
                for i in range(8, 39):
                    year = int(old.cell_value(i, 1))
                    for month, value in enumerate(old.row_values(i, 2, 14), 1):
                        day = month_end(year, month)
                        amount = price(value)
                        if day in points:
                            if day not in ("2025-11-30", "2025-12-31") or points[day] != amount:
                                raise ValueError(f"Conflicting overlap for {name} on {day}")
                            overlaps += 1
                        points[day] = amount
            expected[meta] = sorted(points.items())
    counts = (len({meta[0] for meta in expected}), len(expected), sum(map(len, expected.values())))
    if counts != (26, 31, 1493) or (missing, overlaps) != (20, 6):
        raise ValueError("Review product, series, price, missing marker and overlap counts.")
    return expected


MODEL = r"""
const fs = require("node:fs"), vm = require("node:vm");
const html = fs.readFileSync("docs/mercado.html", "utf8");
const context = {module: {exports: {}}, TextEncoder, TextDecoder, File,
                 crypto: require("node:crypto").webcrypto};
vm.runInNewContext(html.match(/<script>([\s\S]*?)<\/script>/)[1], context);
const {readDeralFiles, nominalSeriesCSV} = context.module.exports;
const raw = JSON.parse(fs.readFileSync(0, "utf8"));
const files = Object.entries(raw).map(([name, data]) => new File([Buffer.from(data, "base64")], name));
readDeralFiles(files, process.argv[1]).then(series => {
  for (const s of series) {
    const meta = [s.product, s.market, s.unit, s.kind, s.frequency, s.source];
    const points = s.points.map(p => [p.date, p.value]);
    console.log(JSON.stringify([meta, points, nominalSeriesCSV(s)]));
  }
});
"""


def check(paths):
    files = verified_files(paths)
    expected = expected_series(files)
    # Pass the exact bytes already checked, without reopening the paths.
    payload = {name: b64encode(data).decode("ascii") for name, data in files.items()}
    result = subprocess.run(["node", "-e", MODEL, AS_OF], cwd=ROOT, input=json.dumps(payload).encode(),
                            capture_output=True, timeout=60, check=True)
    for line in result.stdout.splitlines():
        meta, points, exported = json.loads(line, parse_float=Decimal)
        source = expected.pop(tuple(meta), None)
        if not source or [tuple(p) for p in points] != source:
            raise ValueError(f"Mercado differs from the DERAL original for {meta[1]} ({meta[3]})")
        [row] = normalized_market_csv(exported, as_of=AS_OF)[1]
        if row[:6] != meta or [(day, Decimal(v)) for day, v in row[6]] != source:
            raise ValueError(f"Nominal CSV differs from the DERAL original for {meta[1]} ({meta[3]})")
    if expected:
        raise ValueError(f"Missing DERAL series in Mercado: {len(expected)}")
    print("DERAL and nominal CSV verified for 26 products, 31 series, 1493 observations,"
          " 20 missing markers and 6 identical overlaps.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("files", type=Path, nargs=3, metavar=tuple(EDITIONS))
    check(parser.parse_args().files)
