"""Read-only, explicit source checks; do not publish any price dataset."""
import tempfile
from pathlib import Path
from urllib.request import Request, urlopen
from urllib.parse import urlparse
from agrofinbr import read_deral_history, summarize_market, download_ipca
from agrofinbr.market_history import DERAL_SHEETS
import json

URL="https://www.agricultura.pr.gov.br/system/files/publico/Precos/sh95recebido.xls"
MAX_BYTES=20*1024*1024

def main():
    with urlopen(Request(URL,headers={"User-Agent":"AgroFinBR public workbook verification"}),timeout=30) as response:
        endpoint=urlparse(response.geturl())
        if endpoint.scheme!="https" or endpoint.hostname!="www.agricultura.pr.gov.br":
            raise ValueError("Unexpected redirect.")
        raw=response.read(MAX_BYTES+1)
    if len(raw)>MAX_BYTES or not raw.startswith(bytes.fromhex("d0cf11e0a1b11ae1")):
        raise ValueError("Unexpected XLS response.")
    with tempfile.TemporaryDirectory() as tmp:
        path=Path(tmp)/"historico.xls"
        path.write_bytes(raw)
        import xlrd
        book=xlrd.open_workbook(str(path),on_demand=True)
        data_tabs=set()
        for sheet in book.sheets():
            if sheet.nrows>=8 and sheet.ncols>=14 and str(sheet.cell_value(7,1)).strip().upper()=="ANO":
                data_tabs.add(sheet.name)
                print("DERAL layout:",repr(sheet.name),repr(str(sheet.cell_value(5,3))[:100]),repr([str(sheet.cell_value(5,c))[:60] for c in range(11,min(sheet.ncols,15))]))
        print("DERAL sheets:",len(book.sheet_names()),"monthly layouts:",len(data_tabs),"mapped:",len(DERAL_SHEETS))
        print("DERAL unmapped:", sorted(data_tabs-set(DERAL_SHEETS)))
        assert data_tabs==set(DERAL_SHEETS)
        book.release_resources()
        data=read_deral_history(path)
        reports=summarize_market(data)
        assert len(reports)==len(DERAL_SHEETS)+1
        assert sum(r.observations for r in reports)<=30000-10252
        print("DERAL total:",len(reports),sum(r.observations for r in reports))
        for r in reports:
            assert r.observations>=12
            print("DERAL verified:",r.product,r.market,r.unit,r.observations,r.first_date,r.latest_date)
    ipca=download_ipca()
    assert len(ipca[1])>300
    print("SIDRA verified:",len(ipca[1]),"months",ipca[1][0][0],ipca[1][-1][0])
    print("IPCA_CANDIDATE="+json.dumps(ipca,separators=(",",":")),flush=True)
    from build_market_offline import render_local_market, ROOT
    html=render_local_market((ROOT/"docs/mercado.html").read_text(encoding="utf-8"),data,ipca)
    # Validate the generated local file in the browser without saving or publishing data.
    import shutil
    import subprocess
    chrome=next((p for name in ("google-chrome","chromium","chromium-browser") if (p:=shutil.which(name))),None)
    if not chrome:
        raise ValueError("Chromium unavailable for real local viewer validation.")
    with tempfile.TemporaryDirectory() as tmp:
        file=Path(tmp)/"mercado-local.html"
        file.write_text(html,encoding="utf-8")
        result=subprocess.run([chrome,"--headless=new","--disable-gpu","--no-sandbox",
                               "--disable-background-networking","--disable-dev-shm-usage",
                               "--user-data-dir="+str(Path(tmp)/"profile"),"--dump-dom",file.as_uri()],
                               check=True,capture_output=True,text=True,timeout=35)
        assert 'id="offline-banner" hidden' not in result.stdout
        assert str(sum(r.observations for r in reports))+" observações DERAL" in result.stdout
        assert "histórico convertido localmente" in result.stdout
        assert "Refused to execute inline script" not in result.stderr
        print("DERAL + IPCA self-contained local browser viewer verified.")

if __name__=="__main__":
    main()
