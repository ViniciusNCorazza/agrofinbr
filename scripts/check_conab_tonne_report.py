"""Validate native tonne sidecars independently of the Conab normalizer."""
import argparse
from collections import Counter
from fractions import Fraction
import json
from pathlib import Path
import re

SCHEMA = "agrofinbr-conab-native-tonne-v1"
LAYERS = ("variavel", "operacional", "total")
UNITS = ("brl_ha", "brl_t")


def require(ok, message):
    if not ok:
        raise ValueError(message)


def rational(value):
    require(isinstance(value, str) and len(value) <= 100 and
            re.fullmatch(r"\d+(?:\.\d+)?(?:[eE][+-]?\d{1,3})?", value) is not None,
            "Invalid decimal string")
    result = Fraction(value)
    require(0 <= result <= 10**9, "Number out of range")
    return result


def coordinate(value):
    return isinstance(value, str) and re.fullmatch(r"[A-Z]{1,3}[1-9]\d{0,6}", value) is not None


def validate(primary, native):
    require(native.get("schema") == SCHEMA and "audit" not in native and "sheets" not in native,
            "Wrong or mixed native schema")
    a, b = primary["audit"], native["native_audit"]
    require(all(a[k] == b[k] for k in ("source","url","sha256","worksheets")),
            "Source identity mismatch")
    rows, side = primary["sheets"], native["worksheets"]
    require(len(rows) == len(side) == a["worksheets"], "Worksheet count mismatch")
    require(len({r["sheet"] for r in rows}) == len(rows), "Duplicate sheet")
    require([r["sheet"] for r in rows] == [r["sheet"] for r in side], "Worksheet identity mismatch")
    counts = Counter(r["status"] for r in side)
    require(dict(counts) == b["counts"], "Disposition count mismatch")
    require(set(counts) <= {"index","review","not_applicable","accepted_native_local"}, "Unknown disposition")
    require(dict(Counter(r["reason"] for r in side if r["status"]=="review")) == b["review_reasons"],
            "Review reason count mismatch")
    for old, row in zip(rows, side):
        require((old["status"] == "index") == (row["status"] == "index"), "Index mismatch")
        if row["status"] != "accepted_native_local":
            require("costs" not in row, "Quarantined sheet exposes costs")
            continue
        require(old["status"] == "review" and row["native_unit"] == "BRL/t", "Mixed reference")
        require(row["source_group"] == a["source"] and row["source_url"] == a["url"] and
                row["source_sha256"] == a["sha256"], "Record provenance mismatch")
        require(row["productivity_basis"] == "explicit_per_hectare", "Unverified productivity")
        original = rational(row["productivity_original"])
        unit = row["productivity_unit"]
        require(unit in ("kg/ha","t/ha"), "Wrong productivity unit")
        kg = rational(row["productivity_kg_ha"])
        require(0 < kg <= 10**6 and kg == original * (1000 if unit=="t/ha" else 1),
                "Productivity conversion mismatch")
        tonnes = kg / 1000
        require(set(row["column_headers"]) == set(UNITS) and all(coordinate(v) for v in row["column_headers"].values()),
                "Header coordinates missing")
        bounded_wheat = "excluded_sack_header" in row
        if bounded_wheat:
            header = row["column_headers"]["brl_ha"]
            require(a["source"] == "trigo" and header.startswith("B") and header[1:].isdigit()
                    and row["column_headers"]["brl_t"] == "C" + header[1:]
                    and row["excluded_sack_header"] == "D" + header[1:], "Invalid wheat header bounds")
            header_row = int(header[1:])
            layer_rows = set()
        require(set(row["costs"]) == set(LAYERS), "Layer mismatch")
        values = {}
        for layer in LAYERS:
            item = row["costs"][layer]
            require(set(item) == {*UNITS,"cells"} and set(item["cells"]) == set(UNITS) and
                    all(coordinate(v) for v in item["cells"].values()), "Mixed or missing original units")
            if bounded_wheat:
                hectare_cell = item["cells"]["brl_ha"]
                require(hectare_cell.startswith("B") and hectare_cell[1:].isdigit()
                        and item["cells"]["brl_t"] == "C" + hectare_cell[1:], "Invalid wheat cost columns")
                layer_row = int(hectare_cell[1:])
                require(layer_row > header_row and layer_row not in layer_rows, "Invalid wheat layer row")
                layer_rows.add(layer_row)
            ha, tonne = (rational(item[u]) for u in UNITS)
            # Exact independent rational arithmetic, in native units.
            require(abs(ha / tonnes - tonne) <= Fraction(2,100) + Fraction(1,100)/tonnes,
                    "Native unit reconciliation failed")
            values[layer] = (ha, tonne)
        for i in range(2):
            x,y,z=(values[layer][i] for layer in LAYERS)
            require(0 <= x <= y <= z and z > 0, "Invalid layer ordering")
    return counts["accepted_native_local"]


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("primary",type=Path)
    p.add_argument("native",type=Path)
    args=p.parse_args()
    for path in (args.primary,args.native):
        require(path.stat().st_size <= 32*1024*1024,"Report exceeds validation limit")
    accepted=validate(json.loads(args.primary.read_text(encoding="utf-8")),
                      json.loads(args.native.read_text(encoding="utf-8")))
    print("NATIVE_TONNE_VALIDATION",accepted,"accepted references independently reconciled")


if __name__=="__main__":
    main()
