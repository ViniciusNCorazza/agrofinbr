"""Review source files before publishing any normalized data.

The Painel Commodities CSV catalog explicitly permits reuse with attribution
to both the original source and the panel. CONAB prohibits sale of its data.
This inspection does not use the CONAB interactive query or the B3 hub.
All downloaded files are transient. No credentials or private data.
"""
import csv
import hashlib
import io
import json
from urllib.request import Request,urlopen
from urllib.parse import urlparse

BASE="https://painelcommodities.com.br/dados/"
FILES={
    "boi":"conab-boi.csv", "milho":"conab-milho.csv", "soja":"conab-soja.csv",
    "leite":"conab-leite-de-vaca.csv", "arroz":"conab-arroz.csv",
    "trigo":"conab-trigo.csv","mandioca":"conab-raiz-de-mandioca.csv",
    "cana":"conab-cana-de-acucar.csv","sorgo":"conab-sorgo-granifero.csv",
    "suino":"conab-suino.csv","frango_vivo":"conab-frango.csv",
    "feijao_generico":"conab-feijao.csv","algodao_pluma":"conab-algodao-em-pluma.csv",
    "algodao_caroco":"conab-algodao-em-caroco.csv","laranja_generica":"conab-laranja.csv",
    "ovos":"conab-ovos-de-galinha.csv",
}
SIDRA=("https://apisidra.ibge.gov.br/values/t/1092/n1/all/v/284/p/all/"
       "c12716/115236/c18/992,56,111735/c12529/118225")


def get(url, limit=2*1024*1024):
    expected=urlparse(url)
    if expected.scheme!="https" or expected.hostname not in ("painelcommodities.com.br","apisidra.ibge.gov.br"):
        raise ValueError("Unexpected source.")
    with urlopen(Request(url,headers={"User-Agent":"AgroFinBR noncommercial source-format review"}),timeout=25) as response:
        actual=urlparse(response.geturl())
        if actual.scheme!="https" or actual.hostname!=expected.hostname:
            raise ValueError("Unexpected redirect.")
        raw=response.read(limit+1)
    if not raw or len(raw)>limit:
        raise ValueError("Empty or oversized response.")
    return raw


def main():
    for product,name in FILES.items():
        try:
            raw=get(BASE+name)
            rows=list(csv.reader(io.StringIO(raw.decode("utf-8-sig")),delimiter=";"))
            if not rows or len(rows)>100000:
                raise ValueError("Unexpected CSV dimensions.")
            print("CSV_LAYOUT",json.dumps([product,name,len(rows)-1,rows[0],rows[1:4],rows[-3:],hashlib.sha256(raw).hexdigest()],ensure_ascii=False),flush=True)
        except (OSError,ValueError,UnicodeError) as exc:
            print("CSV_UNAVAILABLE",product,str(exc)[:160],flush=True)
    raw=get(SIDRA)
    rows=json.loads(raw)
    if not isinstance(rows,list) or len(rows)<2:
        raise ValueError("Unexpected SIDRA rows.")
    print("SIDRA_LAYOUT",json.dumps([len(rows)-1,rows[0],rows[1:7],rows[-6:]],ensure_ascii=False),flush=True)


if __name__=="__main__":
    main()
