"""Inspect an official public workbook before designing a price adapter.

Explicit single download, fixed official URL, no credentials, no publication.
Print bounded layout metadata only; no file or dataset is committed.
"""
import hashlib
from urllib.request import Request, urlopen
from urllib.parse import urlparse

import xlrd

URL = "https://www.agricultura.pr.gov.br/system/files/publico/Precos/sh95recebido.xls"
MAX_BYTES = 20 * 1024 * 1024


def main():
    request = Request(URL, headers={"User-Agent": "AgroFinBR/0.16 (public data format inspection)"})
    with urlopen(request, timeout=30) as response:
        endpoint = urlparse(response.geturl())
        if endpoint.scheme != "https" or endpoint.hostname != "www.agricultura.pr.gov.br":
            raise ValueError("Unexpected source redirect; review manually.")
        content = response.read(MAX_BYTES + 1)
    if not content or len(content) > MAX_BYTES:
        raise ValueError("Empty or oversized workbook.")
    if not content.startswith(bytes.fromhex("d0cf11e0a1b11ae1")):
        raise ValueError("Expected legacy XLS workbook; review source response.")
    print("DERAL workbook bytes:", len(content), "sha256:", hashlib.sha256(content).hexdigest())
    book = xlrd.open_workbook(file_contents=content, on_demand=True)
    print("Sheets:", book.nsheets)
    for sheet in book.sheets()[:12]:
        print("Sheet:", repr(sheet.name), "rows:", sheet.nrows, "columns:", sheet.ncols)
        for r in sorted(set(range(min(8, sheet.nrows))) | set(range(max(0, sheet.nrows - 3), sheet.nrows))):
            cells = [repr(str(sheet.cell_value(r,c))[:100]) for c in range(min(sheet.ncols, 20))]
            print("Row", r + 1, "|", " | ".join(cells))
    book.release_resources()


if __name__ == "__main__":
    main()
