"""Read-only, explicit source checks; do not publish any price dataset."""
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import time
from urllib.error import HTTPError
from urllib.parse import urlparse
from urllib.request import Request, urlopen

from agrofinbr import download_ipca, read_deral_history, summarize_market
from agrofinbr.market_history import DERAL_SHEETS

sys.path.insert(0, str(Path(__file__).resolve().parent))
from inspect_conab_costs import transient_transport

URL = "https://www.agricultura.pr.gov.br/system/files/publico/Precos/sh95recebido.xls"
MAX_BYTES = 20 * 1024 * 1024
DERAL_MAGIC = bytes.fromhex("d0cf11e0a1b11ae1")


def _retry_detail(exc):
    if isinstance(exc, HTTPError):
        return f"HTTP {exc.code}"
    cause = getattr(exc, "reason", None) or exc
    detail = type(cause).__name__
    if isinstance(getattr(cause, "errno", None), int):
        detail += f" errno={cause.errno}"
    return detail


def fetch_deral_bytes(url=URL, limit=MAX_BYTES):
    """Fetch the official DERAL workbook once, retrying only transient transport failures."""
    for attempt in range(1, 4):
        try:
            with urlopen(
                Request(url, headers={"User-Agent": "AgroFinBR public workbook verification"}),
                timeout=30,
            ) as response:
                endpoint = urlparse(response.geturl())
                if endpoint.scheme != "https" or endpoint.hostname != "www.agricultura.pr.gov.br":
                    raise ValueError("Unexpected redirect.")
                raw = response.read(limit + 1)
            if len(raw) > limit or not raw.startswith(DERAL_MAGIC):
                raise ValueError("Unexpected XLS response.")
            return raw
        except OSError as exc:
            retry = transient_transport(exc)
            detail = _retry_detail(exc)
            if isinstance(exc, HTTPError):
                exc.close()
            if not retry or attempt == 3:
                print("DERAL_SOURCE_FAILURE", detail, "attempt", attempt, flush=True)
                raise
            print("DERAL_SOURCE_RETRY", detail, "attempt", attempt, flush=True)
            time.sleep(attempt)
    raise AssertionError("Unreachable retry state")


def fetch_ipca_with_retry(fetch=download_ipca):
    """Fetch official SIDRA IPCA index, retrying only transient transport failures."""
    for attempt in range(1, 4):
        try:
            return fetch()
        except OSError as exc:
            retry = transient_transport(exc)
            detail = _retry_detail(exc)
            if isinstance(exc, HTTPError):
                exc.close()
            if not retry or attempt == 3:
                print("SIDRA_SOURCE_FAILURE", detail, "attempt", attempt, flush=True)
                raise
            print("SIDRA_SOURCE_RETRY", detail, "attempt", attempt, flush=True)
            time.sleep(attempt)
    raise AssertionError("Unreachable retry state")


def render_local_viewer(chrome, html):
    """Render offline viewer HTML via Chromium; retry one process timeout only with fresh profile."""
    for attempt in (1, 2):
        with tempfile.TemporaryDirectory(prefix="agrofinbr-offline-") as tmp:
            tmp_dir = Path(tmp)
            file = tmp_dir / "mercado-local.html"
            profile = tmp_dir / "profile"
            file.write_text(html, encoding="utf-8")
            args = [
                chrome,
                "--headless=new",
                "--disable-gpu",
                "--no-sandbox",
                "--disable-dev-shm-usage",
                "--disable-background-networking",
                "--disable-component-update",
                "--no-first-run",
                "--no-default-browser-check",
                "--disable-extensions",
                "--user-data-dir=" + str(profile),
                "--dump-dom",
                file.as_uri(),
            ]
            try:
                return subprocess.run(
                    args,
                    check=True,
                    capture_output=True,
                    text=True,
                    encoding="utf-8",
                    errors="replace",
                    timeout=35,
                )
            except subprocess.TimeoutExpired:
                print(f"Offline viewer timeout: attempt {attempt}/2, 35 s.", file=sys.stderr, flush=True)
                if attempt == 2:
                    raise
    raise AssertionError("Unreachable retry state")


def main():
    raw = fetch_deral_bytes()
    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp) / "historico.xls"
        path.write_bytes(raw)
        import xlrd

        book = xlrd.open_workbook(str(path), on_demand=True)
        data_tabs = set()
        for sheet in book.sheets():
            if sheet.nrows >= 8 and sheet.ncols >= 14 and str(sheet.cell_value(7, 1)).strip().upper() == "ANO":
                data_tabs.add(sheet.name)
                print(
                    "DERAL layout:",
                    repr(sheet.name),
                    repr(str(sheet.cell_value(5, 3))[:100]),
                    repr([str(sheet.cell_value(5, c))[:60] for c in range(11, min(sheet.ncols, 15))]),
                )
        print("DERAL sheets:", len(book.sheet_names()), "monthly layouts:", len(data_tabs), "mapped:", len(DERAL_SHEETS))
        print("DERAL unmapped:", sorted(data_tabs - set(DERAL_SHEETS)))
        assert data_tabs == set(DERAL_SHEETS)
        book.release_resources()
        data = read_deral_history(path)
        reports = summarize_market(data)
        assert len(reports) == len(DERAL_SHEETS) + 1
        assert sum(r.observations for r in reports) <= 30000 - 10252
        print("DERAL total:", len(reports), sum(r.observations for r in reports))
        for r in reports:
            assert r.observations >= 12
            print("DERAL verified:", r.product, r.market, r.unit, r.observations, r.first_date, r.latest_date)
    ipca = fetch_ipca_with_retry()
    assert len(ipca[1]) > 300
    print("SIDRA verified:", len(ipca[1]), "months", ipca[1][0][0], ipca[1][-1][0])
    print("IPCA_CANDIDATE=" + json.dumps(ipca, separators=(",", ":")), flush=True)
    from build_market_offline import render_local_market, ROOT

    html = render_local_market((ROOT / "docs/mercado.html").read_text(encoding="utf-8"), data, ipca)
    chrome = next((p for name in ("google-chrome", "chromium", "chromium-browser") if (p := shutil.which(name))), None)
    if not chrome:
        raise ValueError("Chromium unavailable for real local viewer validation.")
    result = render_local_viewer(chrome, html)
    assert 'id="offline-banner" hidden' not in result.stdout
    assert str(sum(r.observations for r in reports)) + " observações DERAL" in result.stdout
    assert "histórico convertido localmente" in result.stdout
    assert "Refused to execute inline script" not in result.stderr
    print("DERAL + IPCA self-contained local browser viewer verified.")


if __name__ == "__main__":
    main()
