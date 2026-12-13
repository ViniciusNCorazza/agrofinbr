"""Verify every embedded public IBGE observation. No network unless --online."""
import argparse
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
import re

from agrofinbr.http import get_json
from agrofinbr.regional import UF_CODES, _CROPS, _PERENNIALS

DOCS = Path(__file__).resolve().parents[1] / "docs"
HERDS = "2670 2675 2672 32794 32795 2681 2677 32796 32793 2680".split()
GOODS = "2682 2685 2686 2687 2683 2684".split()
TABLES = {
    1612: ("81", list(_CROPS.values()), ["216", "214"], 1974),
    1613: ("82", list(_PERENNIALS.values()), ["216", "214"], 2002),
    3939: ("79", HERDS, ["105"], 1974),
    74: ("80", GOODS, ["106"], 1974),
}
GUIDED = {"soja": "2713", "milho": "2711", "cafe": "31619", "canephora": "31620"}
END = 2025


def unit(var, code):
    if var == "106":
        return {"2682": "Mil litros", "2685": "Mil dúzias", "2686": "Mil dúzias"}.get(code, "Quilogramas")
    return {"216": "Hectares", "214": "Toneladas", "105": "Cabeças"}[var]


def query(table, level, cats=None):
    cl, codes, variables, start = TABLES[table]
    if cats is None:
        cats = codes
    return (f"https://apisidra.ibge.gov.br/values/t/{table}/n{level}/all/v/{','.join(variables)}"
            f"/p/{start}-{END}/c{cl}/{','.join(cats)}")


def normalize(rows, table, level, cats=None):
    _, codes, variables, start = TABLES[table]
    if cats is None:
        cats = codes
    states = UF_CODES if level == 3 else {"1"}
    cells = {}
    for row in rows[1:]:
        geo, var, year, code = (row[k] for k in ("D1C", "D2C", "D3C", "D4C"))
        raw = row["V"]
        key = (code, geo, var, year)
        if (key in cells or geo not in states or var not in variables or code not in cats
                or row["NC"] != str(level) or row["MN"] != unit(var, code)
                or not re.fullmatch(r"[0-9]{4}", year) or not start <= int(year) <= END
                or not re.fullmatch(r"(?:0|[1-9][0-9]{0,13}|-|[.]{2,3}|X)", raw)):
            raise ValueError(f"Review dimensions, duplicates, markers or units for {key}")
        cells[key] = int(raw) if raw.isdigit() else raw
    if len(cells) != len(states) * len(cats) * len(variables) * (END + 1 - start):
        raise ValueError(f"Incomplete table {table}, level {level}")
    return {code: {geo: [[cells[code, geo, v, str(y)] for y in range(start, END+1)]
                         for v in variables] for geo in sorted(states)} for code in cats}


def collect(fetch):
    data = {}
    for table, (_, codes, _, _) in TABLES.items():
        for level in (1, 3):
            # Bound response size even for 52 years across all states.
            for start in range(0, len(codes), 10):
                cats = codes[start:start+10]
                part = normalize(fetch(query(table, level, cats)), table, level, cats)
                for code, locations in part.items():
                    data.setdefault(code, {}).update(locations)
    return data


def embedded(page, name):
    text = (DOCS / (page + ".html")).read_text()
    return json.loads(re.search(r"^const " + name + "=(.*);$", text, re.M)[1])


def check(online):
    data = embedded("painel", "PRODUCTION")
    if online and collect(lambda url: get_json(url, 90)) != data:
        raise ValueError("SIDRA differs from the embedded release. Review revisions before updating.")
    assert embedded("projeto", "YIELDS") == {key: data[code] for key, code in GUIDED.items()}
    assert set(data) == {c for _, codes, _, _ in TABLES.values() for c in codes}
    totals = Counter()
    for _, codes, variables, first in TABLES.values():
        for code in codes:
            assert set(data[code]) == UF_CODES | {"1"}
            for rows in data[code].values():
                assert len(rows) == len(variables)
                for vector in rows:
                    assert len(vector) == END + 1 - first
                    for value in vector:
                        if type(value) is int and 0 < value < 10**14:
                            totals["positive"] += 1
                        elif type(value) is int and value == 0:
                            totals["zero"] += 1
                        elif value in ("-", "..", "...", "X"):
                            totals[value] += 1
                        else:
                            raise ValueError("Unreviewed observation")
    digest = sha256(json.dumps(data, sort_keys=True, separators=(",", ":")).encode()).hexdigest()
    assert digest == "1bc5d10e024ea277c6299c3e3e9a4b6cdaeeeb55b3c4811ae78efb81de7d82b9"
    places = embedded("painel", "PLACES")
    assert places == embedded("projeto", "PLACES") and set(places) == UF_CODES | {"1"}
    print(totals, digest)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--online", action="store_true")
    check(parser.parse_args().online)
