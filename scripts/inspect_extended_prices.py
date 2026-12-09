"""Read-only inspection of published historical files. No fallback or interpolation."""
import argparse
import collections
import csv
import hashlib
import io
import json
import zipfile
from urllib.request import Request,urlopen
from urllib.parse import urlparse

FAO="https://bulks-faostat.fao.org/production/Prices_E_All_Data_(Normalized).zip"
CEPEA={"arabica":"https://cepea.org.br/br/indicador/series/cafe.aspx?id=23",
       "robusta":"https://cepea.org.br/br/indicador/series/cafe.aspx?id=24"}
WB="https://thedocs.worldbank.org/en/doc/74e8be41ceb20fa0da750cda2f6b9e4e-0050012026/related/CMO-Historical-Data-Monthly.xlsx"

def get(url,limit):
    origin=urlparse(url)
    with urlopen(Request(url,headers={"User-Agent":"AgroFinBR historical source verification"}),timeout=60) as r:
        actual=urlparse(r.geturl())
        if actual.scheme!="https" or actual.hostname not in (origin.hostname, "www."+origin.hostname):
            raise ValueError("Unexpected source redirect.")
        raw=r.read(limit+1)
        if not raw or len(raw)>limit:
            raise ValueError("Empty or oversized source.")
        print("SOURCE",url,"bytes",len(raw),"sha256",hashlib.sha256(raw).hexdigest(),flush=True)
        return raw

def fao():
    raw=get(FAO,35*1024*1024)
    with zipfile.ZipFile(io.BytesIO(raw)) as z:
        name=next(n for n in z.namelist() if n.endswith("Prices_E_All_Data_(Normalized).csv"))
        if z.getinfo(name).file_size>400*1024*1024:
            raise ValueError("Unexpected expanded file size.")
        with z.open(name) as stream:
            rows=csv.DictReader(io.TextIOWrapper(stream,encoding="latin-1",newline=""))
            print("FAO_HEADER",json.dumps(rows.fieldnames))
            groups=collections.defaultdict(list)
            flags=collections.Counter()
            for row in rows:
                if row["Area"]!="Brazil":continue
                flags[row["Flag"]]+=1
                if row.get("Element")!="Producer Price (LCU/tonne)":continue
                groups[(row["Item"],row["Unit"],row["Flag"])].append((row["Year"],row.get("Months"),row["Value"]))
            print("FAO_FLAGS",dict(flags))
            for key,points in sorted(groups.items()):
                print("FAO_SERIES",json.dumps([key,len(points),points[:2],points[-2:]]))
            for key,points in sorted(groups.items()):
                if key[2]=="A":
                    print("FAO_CANDIDATE="+json.dumps([key,points],separators=(",",":")),flush=True)
def cepea(name):
    raw=get(CEPEA[name],10*1024*1024)
    if not raw.startswith(bytes.fromhex("d0cf11e0a1b11ae1")):
        print("CEPEA_UNAVAILABLE: direct download did not return a recognized XLS; no bypass.")
        return
    import xlrd
    # Some legacy XLS files have inconsistent OLE directory allocation metadata.
    # Read-only recovery is subject to strict table validation before acceptance.
    b=xlrd.open_workbook(file_contents=raw,ignore_workbook_corruption=True)
    for sheet in b.sheets():
        print("CEPEA_LAYOUT",name,sheet.name,sheet.nrows,sheet.ncols)
        for i in range(min(12,sheet.nrows)):
            print("CEPEA_ROW",i,repr(sheet.row_values(i)[:10]))
        for i in range(max(12,sheet.nrows-3),sheet.nrows):
            print("CEPEA_ROW",i,repr(sheet.row_values(i)[:10]))
        for start in range(0,sheet.nrows,250):
            print("CEPEA_ROWS="+json.dumps([name,sheet.name,start,[sheet.row_values(i)[:10] for i in range(start,min(start+250,sheet.nrows))]],ensure_ascii=True,separators=(",",":")),flush=True)
def wb():
    from openpyxl import load_workbook
    raw=get(WB,20*1024*1024)
    book=load_workbook(io.BytesIO(raw),read_only=True,data_only=True)
    print("WB_SHEETS",book.sheetnames)
    for name in ("Monthly Prices","Description"):
        sheet=book[name]
        for i,row in enumerate(sheet.iter_rows(values_only=True)):
            if name=="Monthly Prices" and i<7 or name=="Description" and any(isinstance(v,str) and any(k in v.lower() for k in ("coffee","soybean","maize","cotton","rice","beef","wheat")) for v in row):
                print("WB_ROW",name,i+1,json.dumps(row,default=str,ensure_ascii=True))
            if name=="Monthly Prices" and i>=7:break
    book.close()

if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("source",choices=("fao","arabica","robusta","wb"))
    x=p.parse_args().source
    if x=="fao":fao()
    elif x=="wb":wb()
    else:cepea(x)
