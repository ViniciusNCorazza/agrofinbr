"""Inspect only the official published links on CEPEA indicator pages.
No fallback sources, protection bypass, private endpoints or estimates.
"""
from html.parser import HTMLParser
from urllib.parse import urljoin,urlparse
from urllib.request import Request,urlopen
import argparse,json

PRODUCTS=("acucar","algodao","arroz","bezerro","boi","citros","etanol","feijao","frango","leite","milho","mandioca","ovinos","ovos","soja","suino","tilapia","trigo","hortifruti")
class Links(HTMLParser):
    def __init__(self):super().__init__();self.a=None;self.links=[];self.text=[]
    def handle_starttag(self,tag,attrs):
        if tag=="a":
            self.a=dict(attrs).get("href");self.text=[]
    def handle_data(self,d):
        if self.a is not None:self.text.append(d)
    def handle_endtag(self,tag):
        if tag=="a" and self.a is not None:
            self.links.append((self.a," ".join("".join(self.text).split())));self.a=None

def main():
    p=argparse.ArgumentParser()
    p.add_argument("product",choices=PRODUCTS)
    a=p.parse_args()
    url="https://cepea.org.br/br/indicador/"+a.product+".aspx"
    with urlopen(Request(url,headers={"User-Agent":"AgroFinBR source reference review"}),timeout=40) as r:
        if urlparse(r.geturl()).hostname not in ("cepea.org.br","www.cepea.org.br","www.cepea.esalq.usp.br"):
            raise ValueError("Unexpected CEPEA source redirect")
        body=r.read(2*1024*1024+1)
    if len(body)>2*1024*1024:raise ValueError("Page too large")
    parser=Links();parser.feed(body.decode("utf-8",errors="replace"))
    links=[]
    for href,label in parser.links:
        dest=urljoin(url,href)
        if "/indicador/series/" in dest and urlparse(dest).hostname in ("cepea.org.br","www.cepea.org.br","www.cepea.esalq.usp.br"):
            links.append([dest,label])
    print("OFFICIAL_LINKS="+json.dumps([a.product,links],ensure_ascii=True,separators=(",",":")))
    if not links:raise ValueError("No official historical links available")
if __name__=="__main__":main()
