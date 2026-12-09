"""Read and inspect the exact public historical XLS links discovered from CEPEA.

No invented series, fallback, guessed units, automatic publication or private API.
Output layout and full raw price rows in bounded chunks for human review.
"""
import argparse,hashlib,io,json
from html.parser import HTMLParser
from urllib.request import Request,urlopen
from urllib.parse import urljoin,urlparse
import xlrd

LINKS={
"acucar":["53","308"],"algodao":["54"],"arroz":["91","126"],
"bezerro":["8"],"etanol":["103","104","85"],"feijao":["380","381","378"],
"frango":["181","130"],"leite":["leitep","leitec"],"mandioca":["72","71","90","87"],
"milho":["77"],"ovos":["159"],"soja":["92","12"],"suino":["129","124","182"],
"tilapia":["349"],"trigo":["178","179"],
}
HOSTS=("cepea.org.br","www.cepea.org.br","www.cepea.esalq.usp.br")
class Links(HTMLParser):
    def __init__(self):super().__init__();self.links=[]
    def handle_starttag(self,tag,attrs):
        if tag=="a":
            href=dict(attrs).get("href","")
            if "/indicador/series/" in href:self.links.append(href)

def get(url,limit):
    with urlopen(Request(url,headers={"User-Agent":"AgroFinBR public price archive inspection"}),timeout=45) as r:
        if urlparse(r.geturl()).scheme!="https" or urlparse(r.geturl()).hostname not in HOSTS:
            raise ValueError("Unexpected redirect")
        body=r.read(limit+1)
    if len(body)>limit or not body:raise ValueError("Invalid file size")
    return body

def read(url):
    raw=get(url,15*1024*1024)
    if not raw.startswith(bytes.fromhex("d0cf11e0a1b11ae1")):
        print("UNSUPPORTED_FILE",url,flush=True);return
    book=xlrd.open_workbook(file_contents=raw,ignore_workbook_corruption=True)
    print("XLS_SOURCE="+json.dumps([url,hashlib.sha256(raw).hexdigest(),len(raw)]),flush=True)
    for sh in book.sheets():
        if not sh.nrows:continue
        print("XLS_LAYOUT="+json.dumps([url,sh.name,sh.nrows,sh.ncols,
                  [sh.row_values(i)[:20] for i in range(min(9,sh.nrows))],
                  [sh.row_values(i)[:20] for i in range(max(9,sh.nrows-3),sh.nrows)]],ensure_ascii=True),flush=True)
        if sh.ncols<=12 and sh.nrows<=40000:
            for start in range(0,sh.nrows,200):
                print("XLS_ROWS="+json.dumps([url,sh.name,start,[sh.row_values(i) for i in range(start,min(sh.nrows,start+200))]],ensure_ascii=True,separators=(",",":")),flush=True)
        else:
            print("LAYOUT_NEEDS_REVIEW",url,sh.name)
    book.release_resources()
def main():
    p=argparse.ArgumentParser()
    p.add_argument("product",choices=(*LINKS,"boi-gordo","citros"))
    name=p.parse_args().product
    if name in LINKS:
        urls=["https://cepea.org.br/br/indicador/series/"+name+".aspx?id="+i for i in LINKS[name]]
    else:
        page="https://cepea.org.br/br/indicador/"+name+".aspx"
        parser=Links();parser.feed(get(page,2*1024*1024).decode("utf-8",errors="replace"))
        urls=list(dict.fromkeys(urljoin(page,x) for x in parser.links))
        urls=[u for u in urls if urlparse(u).hostname in HOSTS and urlparse(u).scheme=="https"]
        print("DISCOVERED",json.dumps(urls),flush=True)
    if not urls:raise ValueError("No published XLS link")
    failed=0
    for u in urls:
        try:read(u)
        except Exception as exc:
            print("SOURCE_REVIEW_FAILED",u,type(exc).__name__,str(exc)[:250],flush=True);failed+=1
    if failed:raise ValueError("Some source files failed inspection")
if __name__=="__main__":main()
