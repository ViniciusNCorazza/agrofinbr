"""Validate official ANP retail diesel averages and optionally create LOCAL JSON.

Uses the twelve official national/regional/state files inspected by
inspect_anp_diesel.py. Keeps the ANP historical product names, geography and
frequency separate. Dates use the original week start/month start. No
interpolation, recomputed averages, silent rounding or automatic publication.
"""
import argparse
import calendar
import hashlib
import io
import json
import unicodedata
from collections import Counter, defaultdict
from datetime import date, datetime
from decimal import Decimal, InvalidOperation
from pathlib import Path

from openpyxl import load_workbook
from inspect_anp_diesel import BASE, FILES, download
from agrofinbr import summarize_market, market_json, parse_market_json
from agrofinbr.market import _price, _today

GRADES = {"OLEO DIESEL": "oleo diesel (ANP)", "OLEO DIESEL S10": "diesel S10 (ANP)"}
REGIONS = {"NORTE": "Norte", "NORDESTE": "Nordeste", "CENTRO OESTE": "Centro-Oeste",
           "SUDESTE": "Sudeste", "SUL": "Sul"}
STATES = dict(zip(
    ("ACRE","ALAGOAS","AMAPA","AMAZONAS","BAHIA","CEARA","DISTRITO FEDERAL",
     "ESPIRITO SANTO","GOIAS","MARANHAO","MATO GROSSO","MATO GROSSO DO SUL",
     "MINAS GERAIS","PARA","PARAIBA","PARANA","PERNAMBUCO","PIAUI",
     "RIO DE JANEIRO","RIO GRANDE DO NORTE","RIO GRANDE DO SUL","RONDONIA",
     "RORAIMA","SANTA CATARINA","SAO PAULO","SERGIPE","TOCANTINS"),
    ("AC","AL","AP","AM","BA","CE","DF","ES","GO","MA","MT","MS","MG","PA",
     "PB","PR","PE","PI","RJ","RN","RS","RO","RR","SC","SP","SE","TO")))
MISSING = {"", "-", "--", "N/D", "N.D.", "N/A", "NA", "ND", "N.A.", "S/D", "*"}


def norm(value):
    if not isinstance(value, str):
        return ""
    return " ".join("".join(c for c in unicodedata.normalize("NFKD", value)
                            if not unicodedata.combining(c)).upper().replace("-", " ").split())


def as_date(value):
    if isinstance(value, datetime):
        if value.time().isoformat() != "00:00:00":
            raise ValueError("ANP date contains unexpected time")
        return value.date()
    if type(value) is date:
        return value
    raise ValueError("ANP expected a spreadsheet calendar date")


def retail_price(value):
    if value is None or isinstance(value, str) and value.strip().upper() in MISSING:
        return None
    if isinstance(value, bool):
        raise ValueError("Invalid boolean price")
    try:
        p = Decimal(str(value).replace(",", "."))
    except InvalidOperation as exc:
        raise ValueError("Unrecognized ANP price: " + repr(value)) from exc
    if not p.is_finite() or p < 0:
        raise ValueError("Invalid ANP price")
    if p == 0:
        return None  # no zero-priced retail diesel quotation
    text = format(p, "f")
    if "." in text:
        text = text.rstrip("0").rstrip(".")
    _price(text)  # reject excess precision instead of rounding silently
    return text


def parse_workbook(raw, relative, cutoff):
    """Read the verified header by name, independent of column positions."""
    freq = "weekly" if "semanal" in relative else "monthly"
    scope = next(x for x in ("brasil", "regioes", "estados") if x in relative)
    date_field = "DATA INICIAL" if freq == "weekly" else "MES"
    required = {"PRODUTO", "UNIDADE DE MEDIDA", "PRECO MEDIO REVENDA", date_field}
    if freq == "weekly":
        required.add("DATA FINAL")
    if scope != "brasil":
        required.add("REGIAO")
    if scope == "estados":
        required.add("ESTADO")
    groups = defaultdict(dict)
    stats = Counter()
    book = load_workbook(io.BytesIO(raw), read_only=True, data_only=True)
    try:
        for sheet in book.worksheets:
            header = None
            for row_number, row in enumerate(sheet.iter_rows(values_only=True), 1):
                if header is None:
                    labels = [norm(x) for x in row]
                    if required.issubset(labels):
                        if any(labels.count(k) != 1 for k in required):
                            raise ValueError("Ambiguous ANP header")
                        header = {k: labels.index(k) for k in required}
                    elif row_number >= 30:
                        raise ValueError("Unknown ANP workbook header")
                    continue
                def get(k):
                    return row[header[k]]
                product = norm(get("PRODUTO"))
                if "DIESEL" not in product:
                    continue
                if product not in GRADES:
                    raise ValueError("Unexpected diesel product label " + product)
                stats["diesel_rows"] += 1
                if str(get("UNIDADE DE MEDIDA")).strip().upper() != "R$/L":
                    raise ValueError("Unexpected diesel price unit")
                d = as_date(get(date_field))
                if freq == "weekly":
                    end = as_date(get("DATA FINAL"))
                    if not 0 <= (end - d).days <= 6 or end > cutoff:
                        raise ValueError("Invalid ANP weekly reference")
                else:
                    if d.day != 1 or date(d.year, d.month, calendar.monthrange(d.year,d.month)[1]) > cutoff:
                        raise ValueError("Invalid or incomplete ANP monthly reference")
                if not date(2001, 7, 1) <= d <= cutoff:
                    raise ValueError("ANP date outside historical period")
                if scope == "brasil":
                    place = "Brasil"
                elif scope == "regioes":
                    place = REGIONS[norm(get("REGIAO"))]
                else:
                    # Validate region as well as state; preserve the state-level
                    # series, never combine it with the region's average.
                    REGIONS[norm(get("REGIAO"))]
                    place = STATES[norm(get("ESTADO"))]
                price = retail_price(get("PRECO MEDIO REVENDA"))
                if price is None:
                    stats["missing_or_zero"] += 1
                    continue
                key = ("diesel", place + " / " + GRADES[product], "BRL/L", "retail", freq, "anp")
                day = d.isoformat()
                if day in groups[key]:
                    raise ValueError("Duplicate ANP observation " + repr((key, day)))
                groups[key][day] = price
                stats["retained"] += 1
            if header is None:
                raise ValueError("ANP header not found")
    finally:
        book.close()
    if not groups or stats["retained"] + stats["missing_or_zero"] != stats["diesel_rows"]:
        raise ValueError("No validated diesel prices or inconsistent counts")
    return groups, stats


def make_partitions(groups, cutoff):
    """One local import file per geography and frequency, no data loss."""
    by_place = defaultdict(list)
    for key, observations in sorted(groups.items()):
        by_place[(key[1].split(" / ",1)[0], key[4])].append(
            [*key, [[d,p] for d,p in sorted(observations.items())]])
    partitions = {}
    for (place,freq), rows in sorted(by_place.items()):
        data = ["agrofinbr-market-v1", rows]
        summaries = summarize_market(data, as_of=cutoff.isoformat())
        slug = norm(place).lower().replace(" ","-")
        filename=f"anp-diesel-{slug}-{freq}.json"
        if filename in partitions:
            raise ValueError("Duplicate ANP partition name")
        # Test the exact bounded market-file representation, not only its
        # in-memory summary. No conversion of the published prices.
        text=market_json(data,as_of=cutoff.isoformat())
        if parse_market_json(text,as_of=cutoff.isoformat()) != data:
            raise ValueError("ANP market JSON roundtrip changed observations")
        partitions[filename] = data
        for s in summaries:
            print("VALIDATED", s.market, s.frequency, s.observations,
                  s.first_date, s.latest_date, flush=True)
    return partitions


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--file-index", type=int, choices=range(len(FILES)))
    parser.add_argument("--output-dir", type=Path,
                        help="New local directory; omit to validate without writing")
    parser.add_argument("--confirm-local-use", action="store_true")
    parser.add_argument("--as-of", default=_today().isoformat())
    args = parser.parse_args()
    cutoff = date.fromisoformat(args.as_of)
    if cutoff > _today():
        parser.error("Future cutoff not permitted")
    if args.output_dir and (not args.confirm_local_use or args.output_dir.exists()):
        parser.error("Choose an unused directory and explicitly confirm local use")
    combined = defaultdict(dict)
    origins = []
    for relative in FILES if args.file_index is None else [FILES[args.file_index]]:
        raw = download(relative)
        groups, stats = parse_workbook(raw, relative, cutoff)
        for key, values in groups.items():
            for d, price in values.items():
                if d in combined[key]:
                    raise ValueError("Overlapping source files for series/date " + repr((key,d)))
                combined[key][d] = price
        origins.append({"url":BASE+relative,"sha256":hashlib.sha256(raw).hexdigest(),
                        "counts":dict(stats)})
        print("ROW_COUNTS", relative, json.dumps(dict(stats)), flush=True)
    files = make_partitions(combined, cutoff)
    total = sum(len(s[6]) for data in files.values() for s in data[1])
    if total != sum(x["counts"]["retained"] for x in origins):
        raise ValueError("ANP combined observation count mismatch")
    print("ANP_VALIDATED_TOTAL", len(files), len(combined), total, flush=True)
    if args.output_dir:
        args.output_dir.mkdir()
        for filename, data in files.items():
            (args.output_dir/filename).write_text(market_json(data,as_of=cutoff.isoformat()),encoding="utf-8")
        manifest = {"source":"ANP","as_of":cutoff.isoformat(),"use":"local; review reuse terms before public distribution",
                    "dates":"ANP week start or month start; periods not blended",
                    "observations":total,"series":len(combined),"origins":origins,
                    "partitions":[{"filename":filename,"sha256":hashlib.sha256((args.output_dir/filename).read_bytes()).hexdigest(),
                                   "series":len(data[1]),"observations":sum(len(row[6]) for row in data[1])}
                                  for filename,data in sorted(files.items())]}
        (args.output_dir/"source-audit.json").write_text(json.dumps(manifest,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
        print("Local files written. Import each desired geography/frequency JSON in Mercado; the manifest is provenance only.")


if __name__ == "__main__":
    main()
