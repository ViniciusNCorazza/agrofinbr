"""Read-only audit of official ANP aggregated diesel price workbooks.

No automatic publication, no derived averages, no imputation. Reports layouts
and coverage; exact conversion is a separate review after headers are verified.
"""
import hashlib
import io
import json
import zipfile
from collections import Counter
from urllib.parse import urlparse
from urllib.request import Request, urlopen

from openpypyxl import load_workbook

BASE = ("https://www.gov.br/anp/pt-br/assuntos/precos-e-defesa-da-concorrencia/"
        "precos/precos-revenda-e-de-distribuicao-combustiveis/shlp/")
FILES = [
    f"2001-2012/semanal-{scope}-2004-a-2012.xlsx"
    for scope in ("brasil", "regioes", "estados")
] + [
    f"semanal/semanal-{scope}-desde-2013.xlsx"
    for scope in ("brasil", "regioes", "estados")
] + [
    f"2001-2012/mensal-{scope}-2001-a-2012.xlsx"
    for scope in ("brasil", "regioes", "estados")
] + [
    f"mensal/mensal-{scope}-desde-jan2013.xlsx"
    for scope in ("brasil", "regioes", "estados")
]
LIMIT = 48 * 1024 * 1024


def download(relative):
    url = BASE + relative
    req = Request(url, headers={"User-Agent": "AgroFinBR official source audit"})
    with urlopen(req, timeout=60) as response:
        final = urlparse(response.geturl())
        if final.scheme != "https" or final.hostname != "www.gov.br":
            raise ValueError("Unexpected ANP source redirect")
        raw = response.read(LIMIT + 1)
    if not raw.startswith(b"PK") or len(raw) > LIMIT:
        raise ValueError("Invalid or oversized XLSX")
    with zipfile.ZipFile(io.BytesIO(raw)) as book:
        if sum(x.file_size for x in book.infolist()) > 512 * 1024 * 1024:
            raise ValueError("Expanded workbook exceeds audit limit")
    print("SOURCE", url, len(raw), hashlib.sha256(raw).hexdigest(), flush=True)
    return raw


def report(relative):
    book = load_workbook(io.BytesIO(download(relative)), read_only=True, data_only=True)
    try:
        for sheet in book.worksheets:
            print("SHEET", json.dumps([relative, sheet.title, sheet.max_row, sheet.max_column], ensure_ascii=False))
            counts = Counter()
            examples = {}
            for i, row in enumerate(sheet.iter_rows(values_only=True), start=1):
                if i <= 8:
                    print("LAYOUT", json.dumps([i, row[:30]], default=str, ensure_ascii=False))
                products = [v.strip() for v in row if isinstance(v, str) and "DIESEL" in v.upper()]
                if products:
                    for product in products:
                        counts[product] += 1
                        if product not in examples:
                            examples[product] = [i, row[:30]]
            print("DIESEL_LABEL_COUNTS", json.dumps(dict(counts), ensure_ascii=False), flush=True)
            for product, example in sorted(examples.items()):
                print("FIRST_DIESEL_LABEL_ROW", json.dumps([product, example], default=str, ensure_ascii=False))
    finally:
        book.close()


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("index", type=int, choices=range(len(FILES)))
    report(FILES[parser.parse_args().index])
