"""Review source files before publishing any normalized data.

The Painel Commodities CSV catalog explicitly permits reuse with attribution
to both the original source and the panel. CONAB prohibits sale of its data.
This inspection does not use the CONAB interactive query or the B3 hub.
All downloaded files are transient. No credentials or private data.
"""
import argparse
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


HEADERS={
 "boi":("R$/arroba 15 kg","BRL/15kg"),"milho":("R$/saca 60 kg","BRL/sc60kg"),
 "soja":("R$/saca 60 kg","BRL/sc60kg"),"leite":("R$/litro","BRL/L"),
 "arroz":("R$/saca 50 kg","BRL/sc50kg"),"trigo":("R$/saca 60 kg","BRL/sc60kg"),
 "mandioca":("R$/kg","BRL/kg"),"cana":("R$/kg","BRL/kg"),
 "sorgo":("R$/saca 60 kg","BRL/sc60kg"),"suino":("R$/kg vivo","BRL/kg"),
 "frango_vivo":("R$/kg vivo","BRL/kg"),"feijao_generico":("R$/saca 60 kg","BRL/sc60kg"),
 "algodao_pluma":("R$/arroba 15 kg","BRL/15kg"),"algodao_caroco":("R$/arroba 15 kg","BRL/15kg"),
 "laranja_generica":("R$/kg","BRL/kg"),"ovos":("R$/kg","BRL/kg")}
UFS=set("AC AL AP AM BA CE DF ES GO MA MT MS MG PA PB PR PE PI RJ RN RS RO RR SC SP SE TO".split())

def normalize_csv(product,raw,*,as_of=None):
    from collections import defaultdict
    from datetime import date
    from agrofinbr import summarize_market
    from agrofinbr.market import _price
    header,unit=HEADERS[product]
    rows=list(csv.reader(io.StringIO(raw.decode("utf-8-sig")),delimiter=";"))
    if not 1<len(rows)<=30000 or rows[0]!=["uf","semana",header]:
        raise ValueError("Unexpected price CSV header.")
    groups=defaultdict(dict)
    for row in rows[1:]:
        if len(row)!=3:raise ValueError("Invalid CSV row.")
        uf,day,v=row
        if uf not in UFS or date.fromisoformat(day).weekday()!=0 or day in groups[uf]:
            raise ValueError("Invalid state, week start or duplicate.")
        v=v.replace(",",".");_price(v);groups[uf][day]=v
    data=["agrofinbr-market-v1",[[product,uf,unit,"producer","weekly","conab_painel",[[d,v] for d,v in sorted(points.items())]] for uf,points in sorted(groups.items())]]
    reports=summarize_market(data,as_of=as_of)
    assert sum(s.observations for s in reports)==len(rows)-1
    return data

def crosscheck(data):
    from pathlib import Path
    from datetime import date,timedelta
    from decimal import Decimal
    from statistics import median
    page=(Path(__file__).resolve().parents[1]/"docs/mercado.html").read_text(encoding="utf-8")
    old=json.JSONDecoder().raw_decode(page.split("const SNAPSHOT=",1)[1])[0]
    lookup={(r[0],r[1],r[2]):{d:Decimal(v) for d,v in r[6]} for r in old[1] if r[5]=="conab_siagro"}
    deviations=[]
    for r in data[1]:
        matches=lookup.get(tuple(r[:3]),{})
        for day,v in r[6]:
            end=(date.fromisoformat(day)+timedelta(days=4)).isoformat()
            if end in matches:deviations.append(abs(Decimal(v)/matches[end]-1)*100)
    return {"overlaps":len(deviations),"median_abs_pct":float(median(deviations)) if deviations else None,"max_abs_pct":float(max(deviations)) if deviations else None}

def revision_diff(candidate):
    """Compare incoming rolling files with accepted archive without mutation.

    A missing old point is retained; a changed value must be reviewed.
    Quarantined products/markets remain excluded pending source clarification.
    """
    from pathlib import Path
    from decimal import Decimal
    page=(Path(__file__).resolve().parents[1]/"docs/mercado.html").read_text(encoding="utf-8")
    old=json.JSONDecoder().raw_decode(page.split("const SUPPLEMENTAL=",1)[1])[0]
    product=candidate[1][0][0]
    archive={tuple(r[:6]):dict(r[6]) for r in old[1] if r[0]==product}
    incoming={tuple(r[:6]):dict(r[6]) for r in candidate[1]}
    quarantined={("milho","MT"),("arroz","RS")}
    new_points=old_missing=changed=held=0
    for k,points in incoming.items():
        if (k[0],k[1]) in quarantined or k[0]=="ovos":
            held+=len(points);continue
        previous=archive.get(k,{})
        new_points+=len(points.keys()-previous.keys())
        changed+=sum(Decimal(v)!=Decimal(previous[d]) for d,v in points.items() if d in previous)
    for k,points in archive.items():
        old_missing+=len(points.keys()-incoming.get(k,{}).keys())
    return {"new_points":new_points,"old_points_not_in_new_file_keep":old_missing,"revisions_require_review":changed,"quarantined_points":held}

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("--group",choices=("a","b","c","d","cycle"),required=True)
    args=p.parse_args();groups={"a":list(FILES)[:4],"b":list(FILES)[4:8],"c":list(FILES)[8:12],"d":list(FILES)[12:],"cycle":[]}
    for product in groups[args.group]:
        name=FILES[product];raw=get(BASE+name);data=normalize_csv(product,raw)
        meta=[product,BASE+name,hashlib.sha256(raw).hexdigest(),sum(len(r[6]) for r in data[1]),crosscheck(data)]
        print("CSV_REVIEW="+json.dumps(meta,separators=(",",":")),flush=True)
        print("ARCHIVE_DIFF="+json.dumps([product,revision_diff(data)],separators=(",",":")),flush=True)
        if product!="ovos":print("CSV_CANDIDATE="+json.dumps([meta,data],separators=(",",":")),flush=True)
        else:print("CSV_QUARANTINE ovos: verify kg vs unit independently.",flush=True)
    if args.group=="cycle":
        from agrofinbr.market_intelligence import normalize_slaughter,slaughter_indicators
        raw=get(SIDRA);data=normalize_slaughter(json.loads(raw));results=slaughter_indicators(data)
        print("SIDRA_REVIEW",len(results),results[0].quarter,results[-1].quarter,results[-1],flush=True)
        print("SIDRA_CANDIDATE="+json.dumps([SIDRA,hashlib.sha256(raw).hexdigest(),data],separators=(",",":")),flush=True)

if __name__=="__main__":main()
