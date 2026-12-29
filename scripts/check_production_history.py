"""Verify production, credit and price references. No network unless --online."""
import argparse
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
import re

from agrofinbr.http import get_json
from agrofinbr.regional import UF_CODES, _CROPS, _PERENNIALS

if __package__:
    from .guide_crops import GUIDED
else:
    from guide_crops import GUIDED

DOCS = Path(__file__).resolve().parents[1] / "docs"
HERDS = "2670 2675 2672 32794 32795 2681 2677 32796 32793 2680".split()
GOODS = "2682 2685 2686 2687 2683 2684".split()
AQUA = "32861 32865 32866 32867 32868 32869 32870 32871 32872 32873 32874 32875 32876 32877 32878 32879 32880 32881 32886 32887 32888 32889 32890".split()
# SIDRA 1612 note 2. Watermelons and melons were measured in thousands of
# individual fruits through 2000. Restrict all three variables to the tonne era.
TEMPORARY_FRUITS = {"2709": "Melancia", "2710": "Melão"}
# SIDRA 1613 notes 2 and 4 override the generic "Toneladas" label. Never join
# thousands of individual fruit or bunches to tonnes, or coffee cherries to beans.
# Keep the existing 2002-based vectors for later introductions (with "..." gaps).
PERENNIAL_FIRST = {
    **dict.fromkeys("2718 2719 2722 2726 2740 2743 2744 2746 2748".split(), 1974),
    **dict.fromkeys("2721 2729 2732 90001".split(), 1981),
    **dict.fromkeys("2725 2728 2747".split(), 1988),
    **dict.fromkeys("2717 2720 2724 2730 2731 2733 2734 2735 2736 2737 2738 2739 2741 2742 2745".split(), 2001),
    **dict.fromkeys("2723 31619 31620 45981 83385 83386 83387".split(), 2002),
}
TABLES = {
    3940: ("654", AQUA, ["4146"], 2013),
    1612: ("81", list(_CROPS.values()), ["216", "214"], 1974),
    1613: ("82", list(_PERENNIALS.values()), ["216", "214"], 1974),
    3939: ("79", HERDS, ["105"], 1974),
    74: ("80", GOODS, ["106"], 1974),
}
# Nominal production values start in the first full BRL year. Crops keep
# the physical series' post-transition window for comparable denominators.
VALUE_TABLES = {
    1612: ("81", TABLES[1612][1], ["215"], 1995),
    1613: ("82", TABLES[1613][1], ["215"], 1995),
}
PAM_VALUE_SHA = "53a08569db2c3dd8034ad56963b9ed84d12f3fb813485abe5b3a9c8d0e88db4d"
PPM_VALUE_TABLES = {
    74: ("80", GOODS, ["215"], 1995),
    3940: ("654", AQUA, ["215"], 2013),
}
PPM_VALUE_SHA = "e45288646dd918781ace67c236f0e00b2eaea0c5f53ae5bd3b2458ed452d1af0"
END = 2025


def unit(var, code):
    if var == "4146":
        return "Milheiros" if code in {"32886", "32888", "32890"} else "Quilogramas"
    if var == "106":
        return {"2682": "Mil litros", "2685": "Mil dúzias", "2686": "Mil dúzias"}.get(code, "Quilogramas")
    return {"216": "Hectares", "214": "Toneladas", "215": "Mil Reais", "105": "Cabeças"}[var]


def _first_year(table, code, floor):
    if table == 1612 and code in TEMPORARY_FRUITS:
        return max(floor, 2001)
    return max(floor, PERENNIAL_FIRST[code]) if table == 1613 else floor


def _batch(table, cats, tables):
    classification, codes, variables, floor = tables[table]
    if cats is None:
        cats = codes
    if not cats or len(set(cats)) != len(cats) or not set(cats) <= set(codes):
        raise ValueError("Invalid SIDRA categories")
    periods = {_first_year(table, code, floor) for code in cats}
    if len(periods) != 1:
        raise ValueError("Group SIDRA categories by comparable period")
    return classification, cats, variables, periods.pop()


def query(table, level, cats=None, *, tables=TABLES):
    cl, cats, variables, start = _batch(table, cats, tables)
    return (f"https://apisidra.ibge.gov.br/values/t/{table}/n{level}/all/v/{','.join(variables)}"
            f"/p/{start}-{END}/c{cl}/{','.join(cats)}")


def normalize(rows, table, level, cats=None, *, tables=TABLES):
    _, cats, variables, start = _batch(table, cats, tables)
    states = UF_CODES if level == 3 else {"1"}
    if level not in (1, 3) or not isinstance(rows, list):
        raise ValueError("Invalid source dimensions")
    cells = {}
    for row in rows[1:]:
        if not isinstance(row, dict) or not all(isinstance(row.get(k), str) for k in
                                               ("D1C", "D2C", "D3C", "D4C", "V", "MN", "NC")):
            raise ValueError("Missing or malformed SIDRA fields")
        geo, var, year, code = (row[k] for k in ("D1C", "D2C", "D3C", "D4C"))
        raw = row["V"]
        key = (code, geo, var, year)
        if (key in cells or geo not in states or var not in variables or code not in cats
                or row["NC"] != str(level) or row["MN"] != unit(var, code)
                or not re.fullmatch(r"[0-9]{4}", year) or not start <= int(year) <= END
                or not re.fullmatch(r"(?:0|[1-9][0-9]{0,13}|-|[.]{2,3}|X)", raw)):
            raise ValueError(f"Review dimensions, duplicates, markers or units for {key}")
        fruit = table == 1612 and code in TEMPORARY_FRUITS
        if fruit and row.get("D4N") != TEMPORARY_FRUITS[code]:
            raise ValueError(f"Review the temporary crop label for {key}")
        if (table == 1613 or fruit) and var in ("216", "214"):
            expected = ("1006", "Área colhida") if var == "216" else ("1017", "Quantidade produzida")
            if (row.get("MC"), row.get("D2N")) != expected or row.get("D3N") != year:
                raise ValueError(f"Review the physical observation for {key}")
        if var == "215" and (row.get("MC") != "40" or row.get("D2N") != "Valor da produção"
                             or row.get("D3N") != year or raw in ("..", "X")):
            raise ValueError(f"Review the monetary observation for {key}")
        cells[key] = int(raw) if raw.isdigit() else raw
    if len(cells) != len(states) * len(cats) * len(variables) * (END + 1 - start):
        raise ValueError(f"Incomplete table {table}, level {level}")
    return {code: {geo: [[cells[code, geo, v, str(y)] for y in range(start, END+1)]
                         for v in variables] for geo in sorted(states)} for code in cats}


def collect(fetch, *, tables=TABLES):
    data = {}
    for table, (_, codes, _, floor) in tables.items():
        groups = {}
        for code in codes:
            groups.setdefault(_first_year(table, code, floor), []).append(code)
        # Bound response size even for 52 years across all states.
        batches = [group[i:i+10] for group in groups.values() for i in range(0, len(group), 10)]
        for level in (1, 3):
            for cats in batches:
                rows = fetch(query(table, level, cats, tables=tables))
                part = normalize(rows, table, level, cats, tables=tables)
                for code, locations in part.items():
                    data.setdefault(code, {}).update(locations)
    return data


def _unique_fields(pairs):
    obj = dict(pairs)
    if len(obj) != len(pairs):
        raise ValueError("Duplicate key in embedded data")
    return obj


def embedded(page, name, *, unpack=True):
    text = (DOCS / (page + ".html")).read_text(encoding="utf-8")
    start = re.search(r"^ *const " + name + "=", text, re.M).end()
    data, _ = json.JSONDecoder(object_pairs_hook=_unique_fields).raw_decode(text, start)

    if unpack and name in ("PRODUCTION", "YIELDS"):
        for places in data.values():
            for geo, row in places.items():
                places[geo] = [[int(v) if v.isdigit() else v or "..." for v in vector.split(",")]
                               for vector in row]
    return data


def _collect_values(fetch, tables):
    """Rebuild only variable 215, without downloading physical series again."""
    data = collect(fetch, tables=tables)
    return {code: {geo: ",".join("" if v == "..." else str(v) for v in row[0])
                   for geo, row in geos.items()} for code, geos in data.items()}


def collect_pam_values(fetch):
    return _collect_values(fetch, VALUE_TABLES)


def collect_ppm_values(fetch):
    return _collect_values(fetch, PPM_VALUE_TABLES)


def _verify_values(data, tables, expected_sha, survey):
    first = {code: _first_year(table, code, floor)
             for table, (_, codes, _, floor) in tables.items() for code in codes}
    if (len(first) != sum(len(codes) for _, codes, _, _ in tables.values())
            or not isinstance(data, dict) or data.keys() != first.keys()):
        raise ValueError(f"Review {survey} value categories")
    counts = Counter()
    for code, states in data.items():
        if not isinstance(states, dict) or states.keys() != UF_CODES | {"1"}:
            raise ValueError(f"Review {survey} value territories for {code}")
        for geo, vector in states.items():
            fields = vector.split(",") if isinstance(vector, str) else []
            if len(fields) != END - first[code] + 1:
                raise ValueError(f"Review {survey} value period for {code}/{geo}")
            for raw in fields:
                if raw in ("", "-", "0"):
                    counts[raw or "..."] += 1
                elif re.fullmatch("[1-9][0-9]{0,13}", raw):
                    counts["positive"] += 1
                else:
                    raise ValueError(f"Invalid {survey} value for {code}/{geo}")
    packed = json.dumps(data, sort_keys=True, separators=(",", ":")).encode()
    if sha256(packed).hexdigest() != expected_sha:
        raise ValueError(f"Unreviewed {survey} value change")
    return counts


def verify_pam_values(data):
    return _verify_values(data, VALUE_TABLES, PAM_VALUE_SHA, "PAM")


def verify_ppm_values(data):
    return _verify_values(data, PPM_VALUE_TABLES, PPM_VALUE_SHA, "PPM")


def annual_ipca(data):
    """Sum twelve national monthly index levels in hundredths for each full BRL year."""
    tag, rows = data
    if tag != "agrofinbr-ipca-v1":
        raise ValueError("Unexpected IPCA source")
    expected = [f"{y}-{m:02d}" for y in range(1995, END + 1) for m in range(1, 13)]
    months = [(month, value) for month, value in rows if "1995-01" <= month <= expected[-1]]
    if [month for month, _ in months] != expected:
        raise ValueError("Expected twelve monthly IPCA levels in order per year")
    sums = Counter()
    for month, value in months:
        if not isinstance(value, str) or not re.fullmatch(r"[1-9][0-9]{0,7}(?:\.[0-9]{1,2})?", value):
            raise ValueError("Unexpected IPCA index level")
        whole, _, fraction = value.partition(".")
        sums[month[:4]] += int(whole + fraction.ljust(2, "0"))
    return dict(sums)


def check_pam_values(online=False):
    data = embedded("painel", "PAM_VALUES", unpack=False)
    counts = verify_pam_values(data)
    if annual_ipca(embedded("mercado", "PUBLIC_IPCA")) != embedded("painel", "PAM_IPCA"):
        raise ValueError("Check yearly IPCA sums against the monthly market series")
    if online and collect_pam_values(lambda url: get_json(url, 90)) != data:
        raise ValueError("Review SIDRA monetary revisions before updating")
    print("PAM 215", counts, PAM_VALUE_SHA)


def check_ppm_values(online=False):
    data = embedded("painel", "PPM_VALUES", unpack=False)
    counts = verify_ppm_values(data)
    if online and collect_ppm_values(lambda url: get_json(url, 90)) != data:
        raise ValueError("Review PPM monetary revisions before updating")
    print("PPM 215", counts, PPM_VALUE_SHA)


def _credit_vector(rows, first_year, months, width, digest):
    """Both reviewed SGS series begin in March, in different years."""
    if not isinstance(rows, list) or len(rows) != months:
        raise ValueError("Review BCB credit coverage")
    for i, row in enumerate(rows, start=2):
        month = f"{first_year + i // 12}-{1 + i % 12:02d}"
        if (not isinstance(row, list) or len(row) != width or row[0] != month
                or any(type(n) is not int or n < 0 for n in row[1:])):
            raise ValueError(f"Invalid BCB credit month or value at {month}")
    packed = json.dumps(rows, separators=(",", ":")).encode()
    if sha256(packed).hexdigest() != digest:
        raise ValueError("Unreviewed BCB credit change")


def _verify_sgs_credit(rows, code, expected):
    if not isinstance(rows, list):
        raise ValueError(f"Unexpected SGS {code} response")
    last = max(expected)
    seen = set()
    for row in rows:
        if (not isinstance(row, dict) or row.keys() != {"data", "valor"}
                or not isinstance(row["data"], str) or not isinstance(row["valor"], str)
                or not re.fullmatch(r"01/(?:0[1-9]|1[0-2])/[0-9]{4}", row["data"])
                or not re.fullmatch(r"[0-9]{1,26}(?:\.[0-9]{1,12})?", row["valor"])):
            raise ValueError(f"Invalid SGS {code} monthly observation")
        month = row["data"][6:] + "-" + row["data"][3:5]
        if month in seen:
            raise ValueError(f"Duplicate SGS {code} month {month}")
        seen.add(month)
        # Later releases require separate review. Never extend the snapshot silently.
        if month <= last and (month not in expected or row["valor"] != str(expected[month])):
            raise ValueError(f"Review SGS {code} revision at {month}")
    if not seen.issuperset(expected):
        raise ValueError(f"Missing SGS {code} months")


def check_credit(online):
    from agrofinbr.bcb import SERIES

    early = embedded("painel", "CREDIT_EARLY")
    credit = embedded("painel", "CREDIT")
    _credit_vector(early, 2007, 48, 2, "d91235a6b14ab9afd97bda00b88860549db72a8b9d3fcde3ed67c2efa5f0316a")
    _credit_vector(credit, 2011, 189, 3, "8c9b212439c70db931392860fb9d27acab7337a5aa7d038db8d5e195abc9f0b8")
    flows = {month: flow for month, flow, _ in credit}
    balances = dict(early)
    balances.update((month, stock) for month, _, stock in credit)
    for alias, code, expected in (("rural_credit_pf_originations", 20701, flows),
                                  ("rural_credit_pf_balance", 20609, balances)):
        # SGS returns only dates and values. Pin the source and units to the Python catalog.
        if SERIES.get(alias) != (code, "BRL million"):
            raise ValueError(f"Review SGS code and unit for {alias}")
        if online:
            url = f"https://api.bcb.gov.br/dados/serie/bcdata.sgs.{code}/dados?formato=json"
            _verify_sgs_credit(get_json(url, 45), code, expected)


def panel_prices():
    """Lossless subset in the guide's sales units. Blank slots are missing weeks."""
    from datetime import date
    from decimal import Decimal

    units = {"boi": "15kg", "arroz": "sc50kg", "leite": "L", "cana": "kg", "mandioca": "kg", "laranja_generica": "kg",
             **dict.fromkeys(("soja", "milho", "trigo", "sorgo", "feijao_generico"), "sc60kg")}
    selected = {}
    dates = set()
    for product, state, unit, level, freq, source, points in embedded("mercado", "SUPPLEMENTAL")[1]:
        if product not in units:
            continue
        code = {"boi": "corte", "feijao_generico": "feijao", "laranja_generica": "laranja"}.get(product, product)
        if ((unit, level, freq, source) != ("BRL/" + units[product], "producer", "weekly", "conab_painel")
                or (product, state) in {("milho", "MT"), ("arroz", "RS")} or not points
                or state in selected.setdefault(code, {})):
            raise ValueError(f"Unreviewed series for {product} {state}")
        values = selected[code][state] = {}
        for day, raw in points:
            cents = Decimal(raw) * (100000 if units[product] == "kg" else 100)
            if (not cents.is_finite() or cents <= 0 or cents != int(cents)
                    or date.fromisoformat(day).weekday() != 0 or day in values):
                raise ValueError(f"Review {product} {state} {day}")
            dates.add(day)
            values[day] = str(int(cents))
    weeks = sorted(dates)
    return [weeks, {k: {uf: ",".join(prices.get(day, "") for day in weeks)
                        for uf, prices in states.items()} for k, states in selected.items()}]


def guided_yields():
    """Copy the complete vectors, preserving the dashboard's original SIDRA markers."""
    production = embedded("painel", "PRODUCTION", unpack=False)
    return {key: production[code] for key, code in GUIDED.items()}


def write_references(*, panel=False, yields=False):
    """Stage reviewed reference vectors together before the edition check."""
    from base64 import b64encode

    path = DOCS / "projeto.html"
    text = path.read_text(encoding="utf-8")

    def script_hash(html):
        code = re.search(r"<script>(.*?)</script>", html, re.S).group(1)
        return "sha256-" + b64encode(sha256(code.encode()).digest()).decode()

    updated = text
    for enabled, key, builder in ((panel, "PANEL", panel_prices), (yields, "YIELDS", guided_yields)):
        if enabled:
            payload = json.dumps(builder(), separators=(",", ":"))
            updated, count = re.subn(r"^( *const " + key + r"=).*?;$",
                                     lambda match: match[1] + payload + ";", updated, flags=re.M)
            if count != 1:
                raise ValueError(f"Check the guide template for {key} before updating")
    old = script_hash(text)
    if text.count(old) != 1:
        raise ValueError("Check the guide template and CSP before updating")
    if text == updated:
        return False
    path.write_text(updated.replace(old, script_hash(updated)), encoding="utf-8")
    return True


def check_prices():
    catalog = embedded("mercado", "SNAPSHOT")[1]
    eligible = {"boi": ("corte", "15kg"), "leite": ("leite", "L"),
                "arroz": ("arroz", "sc50kg"), "mandioca": ("mandioca", "t"),
                "cafe_robusta": ("canephora", "sc60kg"),
                **{k: (k, "sc60kg") for k in ("soja", "milho", "trigo", "cafe")}}
    selected = {}
    for product, state, unit_name, kind, frequency, source, points in catalog:
        if product not in eligible:
            continue
        key, expected = eligible[product]
        assert (unit_name, kind, frequency, source) == ("BRL/" + expected, "producer", "weekly", "conab_siagro")
        assert state not in selected.setdefault(key, {}) and len(dict(points)) == len(points)
        selected[key][state] = dict(points)
    assert selected == embedded("projeto", "WEEKLY")
    assert panel_prices() == embedded("projeto", "PANEL")


def collect_cows(fetch):
    """Check the aggregates archive against SIDRA without new HTTP endpoints."""
    result = {}
    for level, places in [(1, {"1"}), (3, UF_CODES)]:
        rows = fetch(f"https://apisidra.ibge.gov.br/values/t/94/n{level}/all/v/107/p/1974-{END}")
        cells = {}
        for row in rows[1:]:
            key = (row["D1C"], row["D3C"])
            raw = row["V"]
            if (row["NC"] != str(level) or row["D2C"] != "107" or row["MN"] != "Cabeças"
                    or row["MC"] != "24" or key in cells or key[0] not in places
                    or (raw != "..." and not re.fullmatch("[0-9]+", raw))):
                raise ValueError("Review PPM geography, unit, marker or duplicate")
            cells[key] = "" if raw == "..." else raw
        years = [str(y) for y in range(1974, END+1)]
        if set(cells) != {(place, year) for place in places for year in years}:
            raise ValueError("Incomplete PPM geography or year")
        for place in places:
            result[place] = ",".join(cells[place, year] for year in years)
    return result


def check_dairy(production, online=False):
    dairy = embedded("projeto", "DAIRY")
    if set(dairy) != UF_CODES | {"1"}:
        raise ValueError("Review PPM dairy territories")
    for place, (milk, cows) in dairy.items():
        if ([int(v) if v else "..." for v in milk.split(",")] != production["2682"][place][0]
                or len(cows.split(",")) != END - 1974 + 1):
            raise ValueError(f"Review PPM milk or cow series for {place}")
    fingerprint = sha256(json.dumps(dairy, sort_keys=True, separators=(",", ":")).encode()).hexdigest()
    if fingerprint != "4e052e534f11dbc3658285a4a7b496e1ee3e3baf785beec8057bbcf50bd91ccc":
        raise ValueError("Unreviewed PPM dairy change")
    expected = {place: cows for place, (_, cows) in dairy.items()}
    if embedded("painel", "PPM_COWS") != expected:
        raise ValueError("PPM 94 cow series differs between dashboard and guide")
    if online and collect_cows(lambda url: get_json(url, 60)) != expected:
        raise ValueError("Review PPM revisions before updating")


def check(online):
    if __package__:
        from .guide_versions import verify
    else:
        from guide_versions import verify
    verify((DOCS / "projeto.html").read_text(encoding="utf-8"))
    check_credit(online)
    check_prices()
    data = embedded("painel", "PRODUCTION")
    check_dairy(data, online)
    check_pam_values(online)
    check_ppm_values(online)
    if online and collect(lambda url: get_json(url, 90)) != data:
        raise ValueError("SIDRA differs from the embedded release. Review revisions before updating.")
    assert embedded("projeto", "YIELDS") == {key: data[code] for key, code in GUIDED.items()}
    assert set(data) == {c for _, codes, _, _ in TABLES.values() for c in codes}
    totals = Counter()
    for table, (_, codes, variables, floor) in TABLES.items():
        for code in codes:
            first = _first_year(table, code, floor)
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
    assert digest == "9c7ab9181033cab2517cb2fdaeb898a0a3f3ce85ef6b478109ceb25bb84c86f8"
    places = embedded("painel", "PLACES")
    assert places == embedded("projeto", "PLACES") and set(places) == UF_CODES | {"1"}
    print(totals, digest)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--online", action="store_true")
    parser.add_argument("--write-panel", action="store_true", help="Sync the reviewed weekly panel into the guide")
    parser.add_argument("--write-yields", action="store_true", help="Sync reviewed PAM crops into the guide")
    args = parser.parse_args()
    if (args.write_panel or args.write_yields) and write_references(panel=args.write_panel, yields=args.write_yields):
        raise SystemExit("References staged locally. Review scripts/guide_versions.py PREVIOUS.html YYYY-MM-DD "
                         "before --write and rerun check_production_history.py.")
    check(args.online)
