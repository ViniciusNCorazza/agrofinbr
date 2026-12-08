"""Review public Conab weekly producer-price reports, with attribution.

No B3 access, interactive query automation, invented prices or publication.
Output a candidate dataset only after reference checks and review.
"""
import argparse
from collections import defaultdict
from datetime import datetime
from html.parser import HTMLParser
import json
import re
import shutil
import subprocess
import tempfile
import time
from pathlib import Path
from urllib.parse import urljoin, urlparse, unquote
from urllib.request import Request, urlopen

from agrofinbr import summarize_market

ARCHIVE = ("https://www.gov.br/conab/pt-br/atuacao/informacoes-agropecuarias/"
           "analises-do-mercado-agropecuario-e-extrativista/analises-de-mercado/"
           "historico-semanal/historico-semanal-resumo-executivo/"
           "desempenho-de-mercado-2026-1")
PICKS = (1,4,8,12,16,20,24,28,32,34,38,40)
PRODUCTS = {
    "ALGODÃO": ("algodao","15 KG","BRL/15kg"),
    "ARROZ": ("arroz","50 KG","BRL/sc50kg"),
    "CAFÉ ARÁBICA": ("cafe","60 KG","BRL/sc60kg"),
    "CAFÉ CONILLON": ("cafe_robusta","60 KG","BRL/sc60kg"),
    "CAFÉ CONILON": ("cafe_robusta","60 KG","BRL/sc60kg"),
    "FEIJÃO PRETO": ("feijao_preto","60 KG","BRL/sc60kg"),
    "FEIJÃO CORES": ("feijao_cores","60 KG","BRL/sc60kg"),
    "LEITE DE VACA": ("leite","L","BRL/L"),
    "RAIZ DE MANDIOCA": ("mandioca","T","BRL/t"),
    "BOI": ("boi","15 KG","BRL/15kg"),
    "SUÍNO INTEGRADO": ("suino_integrado","KG","BRL/kg"),
    "MILHO": ("milho","60 KG","BRL/sc60kg"),
    "SOJA": ("soja","60 KG","BRL/sc60kg"),
    "TRIGO": ("trigo","60 KG","BRL/sc60kg"),
}
GROUPS = {"MILHO": ("PR","MT","BA"),"SOJA": ("BA","MT","RS"),"TRIGO": ("PR","RS")}
NUM = r"(?:\d{1,3}(?:\.\d{3})+|\d+),\d{2}"
PERCENT = r"[+-]?\d+(?:,\d+)?\s*%"
ROW = re.compile(r"^\s*(?P<label>.*?)\s*(?P<uf>[A-Z]{2})\s+"
                 r"(?P<unit>15\s+KG|50\s+KG|60\s+KG|KG|L|T)\s+"
                 r"(?P<values>(?:(?:"+NUM+r"|-|–|—)\s+){0,1}"+NUM+r")\s+"
                 +PERCENT+r"\s+"+PERCENT+r"\s*$")


def parse_table(text):
    """Extract the first-page table only; reject ambiguous groups and units."""
    page=text.split("\f",1)[0]
    m=re.search(r"PREÇO RECEBIDO PELO PRODUTOR\s*[–—-]\s*"
                r"(\d{2}/\d{2}/\d{2,4})\s+a\s+(\d{2}/\d{2}/\d{2,4})",page,re.I)
    if not m or "SIAGRO" not in page.upper() or "PREÇO MÉDIO" not in page.upper():
        raise ValueError("Unrecognized producer-price table.")
    start,end=(datetime.strptime(x,"%d/%m/%y" if len(x)==8 else "%d/%m/%Y").date()
               for x in m.groups())
    if not 0 <= (end-start).days <= 7 or end.year!=2026:
        raise ValueError("Unexpected weekly period.")
    rows=[]
    lines=page[m.end():].splitlines()
    # Some merged cells appear on a line between their two numeric rows.
    # Only attach the standalone TRIGO label to immediately adjacent PR/RS
    # rows with empty labels and the same explicit 60 kg unit.
    for i,line in enumerate(lines):
        if line.strip().upper()!="TRIGO":
            continue
        before=ROW.fullmatch(lines[i-1]) if i>0 else None
        after=ROW.fullmatch(lines[i+1]) if i+1<len(lines) else None
        if not before or not after or before["label"].strip() or after["label"].strip() or (before["uf"],after["uf"])!=("PR","RS") or any(" ".join(x["unit"].split())!="60 KG" for x in (before,after)):
            raise ValueError("Ambiguous standalone wheat label.")
        lines[i-1]="TRIGO "+lines[i-1]
        lines[i]=""
    for line in lines:
        match=ROW.fullmatch(line)
        if match:
            label,uf,unit,values=(match.group(k) for k in ("label","uf","unit","values"))
            rows.append((" ".join(label.upper().split()),uf," ".join(unit.split()),re.findall(NUM,values)))
    result={}
    def add(label,row):
        _,uf,unit,prices=row
        if label not in PRODUCTS:
            return
        product,expected,canonical=PRODUCTS[label]
        if unit!=expected or len(prices)!=(1 if label in ("BOI","SUÍNO INTEGRADO") else 2):
            raise ValueError("Unexpected unit or price columns: "+label)
        key=(product,uf,canonical)
        if key in result:
            raise ValueError("Duplicate price row.")
        result[key]=prices[-1].replace(".","").replace(",",".")
    grouped=set()
    for label,ufs in GROUPS.items():
        indices=[i for i,r in enumerate(rows) if r[0]==label]
        if not indices:
            continue
        starts=[]
        for i in range(len(rows)-len(ufs)+1):
            block=rows[i:i+len(ufs)]
            if tuple(r[1] for r in block)==ufs and all(r[0] in ("",label) for r in block) and all(i<=j<i+len(ufs) for j in indices):
                starts.append(i)
        if len(starts)!=1:
            raise ValueError("Ambiguous multi-state price group: "+label)
        for j in range(starts[0],starts[0]+len(ufs)):
            if j in grouped:
                raise ValueError("Overlapping price groups.")
            grouped.add(j)
            add(label,rows[j])
    for i,row in enumerate(rows):
        if i not in grouped and row[0] not in GROUPS:
            add(row[0],row)
    if len(result)<8 or ("boi","MT","BRL/15kg") not in result:
        raise ValueError("Insufficient recognized table rows.")
    return end.isoformat(),result


def read_url(url,limit):
    def allowed(u):
        e=urlparse(u)
        prefix=urlparse(ARCHIVE).path
        return e.scheme=="https" and e.hostname=="www.gov.br" and (e.path==prefix or e.path.startswith(prefix+"/"))
    if not allowed(url):
        raise ValueError("Unexpected archive URL.")
    req=Request(url,headers={"User-Agent":"AgroFinBR public Conab report review"})
    with urlopen(req,timeout=20) as response:
        if not allowed(response.geturl()):
            raise ValueError("Unexpected archive redirect.")
        raw=response.read(limit+1)
    if len(raw)>limit or not raw:
        raise ValueError("Source exceeds inspection size or empty.")
    return raw


class ArchiveLinks(HTMLParser):
    def __init__(self):
        super().__init__()
        self.links={}
    def handle_starttag(self,tag,attrs):
        if tag!="a":
            return
        url=urljoin(ARCHIVE+"/",dict(attrs).get("href",""))
        e=urlparse(url)
        if e.scheme!="https" or e.hostname!="www.gov.br" or not e.path.startswith(urlparse(ARCHIVE).path+"/"):
            return
        direct=url.removesuffix("/view")
        name=unquote(urlparse(direct).path.rsplit("/",1)[-1])
        m=re.fullmatch(r"desempenho_de_mercado(\d{2})(?:[- ]?2| \(2\))?\.pdf",name,re.I)
        if m:
            n=int(m.group(1))
            if n in self.links and self.links[n]!=direct:
                raise ValueError("Multiple links for one bulletin.")
            self.links[n]=direct


def collect(all_reports=False):
    tool=shutil.which("pdftotext")
    if not tool:
        raise ValueError("Install poppler-utils (pdftotext).")
    links=ArchiveLinks()
    for url in (ARCHIVE,ARCHIVE+"?b_start:int=20"):
        links.feed(read_url(url,2*1024*1024).decode("utf-8"))
    # Exact URLs already reviewed when the original sample was prepared.
    links.links.setdefault(28,ARCHIVE+"/desempenho_de_mercado28.pdf")
    links.links[40]=ARCHIVE+"/desempenho_de_mercado40-2.pdf"
    result=defaultdict(dict)
    provenance=[]
    template=(Path(__file__).resolve().parents[1]/"docs/mercado.html").read_text(encoding="utf-8")
    sample=json.JSONDecoder().raw_decode(template.split("const SNAPSHOT=",1)[1])[0]
    known=defaultdict(dict)
    for product,uf,unit,kind,freq,source,points in sample[1]:
        if (kind,freq,source)==("producer","weekly","conab_siagro"):
            for day,value in points:
                known[day][(product,uf,unit)]=value
    for n in (range(1,41) if all_reports else PICKS):
        url=links.links.get(n)
        if url is None:
            print("CONAB missing listed bulletin:",n,flush=True)
            continue
        time.sleep(1)
        try:
            raw=read_url(url,5*1024*1024)
            if not raw.startswith(b"%PDF-"):
                raise ValueError("Expected PDF.")
            with tempfile.TemporaryDirectory() as tmp:
                file=Path(tmp)/"source.pdf"
                file.write_bytes(raw)
                text=subprocess.run([tool,"-f","1","-l","1","-layout",str(file),"-"],
                                    check=True,capture_output=True,text=True,timeout=20).stdout
            date,values=parse_table(text)
            if n==28 and (date!="2026-07-10" or values.get(("boi","MT","BRL/15kg"))!="309.19"
                          or values.get(("cafe","MG","BRL/sc60kg"))!="1753.75"):
                raise ValueError("Reference bulletin 28 mismatch.")
            if n==40 and (date!="2026-10-02" or values.get(("boi","MT","BRL/15kg"))!="329.33"
                          or values.get(("trigo","PR","BRL/sc60kg"))!="82.01"):
                raise ValueError("Reference bulletin 40 mismatch.")
            from decimal import Decimal
            mismatches=[(key,value,values[key]) for key,value in known[date].items()
                        if key in values and Decimal(values[key])!=Decimal(value)]
            if mismatches:
                print("CONAB sample conflict:",n,repr(mismatches)[:1000],flush=True)
                raise ValueError("Overlapping observation conflicts with reviewed sample.")
            if n==40 and set(known[date])-set(values):
                raise ValueError("Missing reviewed observation in reference bulletin.")
            for key,v in values.items():
                if date in result[key] and result[key][date]!=v:
                    raise ValueError("Conflicting observations.")
            for key,v in values.items():
                result[key][date]=v
            provenance.append([date,url,n,len(values)])
            print("CONAB accepted:",n,date,len(values),flush=True)
        except (OSError,ValueError,subprocess.SubprocessError) as exc:
            print("CONAB skipped:",n,str(exc)[:150],flush=True)
    if not {28,40}.issubset({p[2] for p in provenance}) or len(provenance)<5:
        raise ValueError("Reference checks or minimum report coverage not satisfied; do not publish.")
    data=["agrofinbr-market-v1",[[*k,"producer","weekly","conab_siagro",
          [[d,v] for d,v in sorted(points.items())]] for k,points in sorted(result.items())]]
    summaries=summarize_market(data)
    print("CONAB REVIEW:",len(provenance),"reports,",len(summaries),"series,",sum(x.observations for x in summaries),"observations")
    print("CONAB_CANDIDATE="+json.dumps([data,provenance],ensure_ascii=True,separators=(",",":")))
    return data,provenance


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--noncommercial-review",action="store_true",required=True)
    p.add_argument("--all",action="store_true")
    args=p.parse_args()
    collect(args.all)
