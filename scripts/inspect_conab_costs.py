"""Read-only inventory and workbook audit of official Conab production costs.

No conversion to prices, no interpolation, no automatic release. Reports the
actual structure so future normalizers can verify location, technical system,
crop year, productivity, unit and cost layers independently.
"""
import argparse
import errno
import hashlib
import io
import json
import re
import socket
import time
import unicodedata
import zipfile
from html.parser import HTMLParser
from urllib.parse import urljoin, urlparse, unquote
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

BASE = ("https://www.gov.br/conab/pt-br/atuacao/informacoes-agropecuarias/"
        "custos-de-producao/arquivos-custo-de-producao/")
FILES = {
    "soja": "agricolas/serie-historica-custos-soja-1997-a-2026.xls",
    "milho1": "agricolas/milho/milho_1a_safra_serie_historica_1997-2026.xls",
    "milho2": "agricolas/milho/milho_2a_safra_serie_historica_2005-2026.xls",
    "arabica": "agricolas/seriehistoricacustoscafearabica2003a2025.xls",
    "conilon": "agricolas/seriehistoricacustoscafeconilon2007a2025.xls",
    "trigo": "agricolas/seriehistoricacustostrigo1998a2025.xls",
    "sorgo": "agricolas/seriehistoricacustossorgo2013a2026.xls",
    "aveia": "agricolas/serie-historica-custos-aveia-2012-a-2023.xls",
    "cevada": "agricolas/serie-historica-custos-cevada-2012-a-2023.xls",
    "canola": "agricolas/serie-historica-custos-canola-2010-a-2023.xls",
    "girassol": "agricolas/serie-historica-custos-girassol-1a-e-2a-safras-2013-a-2024.xls",
    "mamona": "agricolas/serie-historica-custos-mamona-2008-a-2025.xlsx",
    "frango": "pecuarios/avicultura-de-corte/serie-historica-custos-avicultura-de-corte-2023-a-2025-1",
}
MAX_FILE = 32 * 1024 * 1024
MAX_HTML = 4 * 1024 * 1024


def checked(url):
    u = urlparse(url)
    if (u.scheme != "https" or u.netloc != "www.gov.br"
            or not unquote(u.path).startswith(urlparse(BASE).path)
            or ".." in unquote(u.path).split("/")):
        raise ValueError("Unexpected Conab origin or path: " + url)
    return url


# Keep retries bounded and limited to transient transport errors. Never retry
# access denials, rate limits, malformed responses or a source's Retry-After.
TRANSIENT_ERRNOS = {errno.ENETUNREACH, errno.EHOSTUNREACH, errno.ECONNRESET,
                    errno.ECONNABORTED, errno.ETIMEDOUT, errno.ECONNREFUSED}


def transient_transport(exc):
    if isinstance(exc, HTTPError):
        return exc.code in (502, 503, 504) and not (exc.headers and exc.headers.get("Retry-After"))
    cause = exc.reason if isinstance(exc, URLError) else exc
    if isinstance(cause, socket.gaierror):
        return cause.errno == socket.EAI_AGAIN
    return isinstance(cause, TimeoutError) or (
        isinstance(cause, OSError) and cause.errno in TRANSIENT_ERRNOS)


def get(url, limit):
    checked(url)
    for attempt in range(1, 4):
        try:
            with urlopen(Request(url, headers={"User-Agent":"AgroFinBR source audit"}), timeout=45) as r:
                checked(r.geturl())
                raw = r.read(limit + 1)
            if not raw or len(raw) > limit:
                raise ValueError("Empty or oversized Conab response")
            return raw
        except OSError as exc:
            retry = transient_transport(exc)
            if isinstance(exc, HTTPError):
                detail = "HTTP " + str(exc.code)
                exc.close()
            else:
                cause = exc.reason if isinstance(exc, URLError) else exc
                detail = type(cause).__name__
                if isinstance(getattr(cause, "errno", None), int):
                    detail += " errno=" + str(cause.errno)
            if not retry or attempt == 3:
                print("CONAB_SOURCE_FAILURE", detail, "attempt", attempt, flush=True)
                raise
            print("CONAB_SOURCE_RETRY", detail, "attempt", attempt, flush=True)
            time.sleep(attempt)
    raise AssertionError("Unreachable retry state")


class Links(HTMLParser):
    def __init__(self):
        super().__init__()
        self.links = []
        self.active = None
    def handle_starttag(self, tag, attrs):
        if tag == "a":
            self.active = [dict(attrs).get("href", ""), []]
    def handle_data(self, data):
        if self.active is not None:
            self.active[1].append(data)
    def handle_endtag(self, tag):
        if tag == "a" and self.active is not None:
            self.links.append((self.active[0], " ".join("".join(self.active[1]).split())))
            self.active = None


def inventory():
    # Follow the official three-page agricultural listing, with no portal
    # query-limit bypass. Record older releases too; don't merge them.
    found = {}
    for offset in (0, 20, 40):
        url = BASE + "agricolas" + ("?b_start:int=" + str(offset) if offset else "")
        parser = Links()
        parser.feed(get(url, MAX_HTML).decode("utf-8"))
        page = {}
        for href, label in parser.links:
            target = urljoin(url, href)
            parsed = urlparse(target)
            if not parsed.path.startswith(urlparse(BASE + "agricolas/").path):
                continue
            if re.search(r"serie|série|hist[oó]ric|\.xlsx?\b", label, re.I) and not parsed.query:
                checked(target)
                page[target] = label
        if not page:
            raise ValueError("No agricultural cost files found on page " + str(offset))
        print("CATALOG_PAGE", offset, len(page), flush=True)
        found.update(page)
    for url, label in sorted(found.items()):
        print("CATALOG_ENTRY", json.dumps([label,url],ensure_ascii=False))
    print("CATALOG_TOTAL",len(found),flush=True)


def normalized(value):
    text = unicodedata.normalize("NFKD", str(value))
    return "".join(c for c in text if not unicodedata.combining(c)).upper()


def inspect_sheet(name, rows, columns, read):
    if rows * columns > 12_000_000 or columns > 4096:
        raise ValueError("Workbook sheet exceeds safe cell limit")
    print("SHEET",json.dumps([name,rows,columns],ensure_ascii=False),flush=True)
    # Search every row for possible summary-cost labels, not just first rows.
    # No acceptance of values until the corresponding column headers are reviewed.
    candidates = {}
    filled = 0
    labels = ("CUSTO VARIAVEL","CUSTO OPERACIONAL","CUSTO TOTAL",
              "PRODUTIVIDADE","MUNICIPIO","SAFRA","TECNOLOGIA")
    for i, row in enumerate(read(), 1):
        filled += sum(v is not None and v != "" for v in row)
        if i <= 12:
            print("LAYOUT",json.dumps([i,list(row[:18])],default=str,ensure_ascii=False))
        for j, v in enumerate(row):
            if not isinstance(v,str) or len(v) > 180:
                continue
            label = normalized(v)
            for wanted in labels:
                if wanted in label:
                    entry = candidates.setdefault(wanted, [0, []])
                    entry[0] += 1
                    if len(entry[1]) < 3:
                        entry[1].append([i,j+1,v])
    print("SHEET_AUDIT",json.dumps({"filled_cells":filled,"labels":candidates},ensure_ascii=False),flush=True)


def inspect(name):
    page = BASE + FILES[name] + "/view"
    parser = Links()
    parser.feed(get(page,MAX_HTML).decode("utf-8"))
    expected = urlparse(page.removesuffix("/view")).path
    links = set()
    for href, _ in parser.links:
        target = urljoin(page,href)
        path = unquote(urlparse(target).path)
        if path == expected + "/@@download/file" or path == expected + "/@@download":
            links.add(checked(target))
    if len(links) != 1:
        raise ValueError("No unambiguous official download link: " + page)
    url = links.pop()
    raw = get(url,MAX_FILE)
    print("SOURCE",url,len(raw),hashlib.sha256(raw).hexdigest(),flush=True)
    if raw.startswith(bytes.fromhex("d0cf11e0a1b11ae1")):
        import xlrd
        book = xlrd.open_workbook(file_contents=raw,on_demand=True)
        try:
            for idx in range(book.nsheets):
                s=book.sheet_by_index(idx)
                inspect_sheet(s.name,s.nrows,s.ncols,lambda: (s.row_values(i) for i in range(s.nrows)))
                book.unload_sheet(idx)
        finally:
            book.release_resources()
    elif raw.startswith(b"PK"):
        from openpyxl import load_workbook
        with zipfile.ZipFile(io.BytesIO(raw)) as z:
            if sum(x.file_size for x in z.infolist()) > 384 * 1024 * 1024:
                raise ValueError("Expanded workbook exceeds audit limit")
        book=load_workbook(io.BytesIO(raw),read_only=True,data_only=True)
        try:
            for s in book.worksheets:
                inspect_sheet(s.title,s.max_row,s.max_column,lambda:s.iter_rows(values_only=True))
        finally:
            book.close()
    else:
        raise ValueError("Download is not a recognized spreadsheet")
    print("WORKBOOK_AUDIT_COMPLETE",name,flush=True)


if __name__ == "__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("source",choices=("catalog",*FILES))
    args=p.parse_args()
    if args.source=="catalog":
        inventory()
    else:
        inspect(args.source)
