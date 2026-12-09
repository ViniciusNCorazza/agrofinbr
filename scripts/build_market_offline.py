"""Build a self-contained local market viewer from official DERAL and IPCA.

The generated HTML contains historical data. Keep it local; do not commit it,
redistribute it or use it commercially without verifying source terms.
Requires the source checkout and optional xlrd. No server, upload or credentials.
"""
import argparse
import base64
import hashlib
import json
from pathlib import Path
import re
from datetime import date

from agrofinbr import download_deral, download_ipca, summarize_market
from agrofinbr.market import _price, _today, MAX_BYTES

ROOT = Path(__file__).resolve().parents[1]
MARKER = "const OFFLINE_HISTORY=null,OFFLINE_IPCA=null;"


def render_local_market(template, history, ipca, *, as_of=None):
    """Validate data and embed JSON in the existing local-only page."""
    summaries=summarize_market(history,as_of=as_of)
    if any(s.source!="deral" or s.kind!="producer" or s.frequency!="monthly" for s in summaries):
        raise ValueError("Local bundle expects DERAL monthly producer-price data.")
    cutoff=_today() if as_of is None else date.fromisoformat(as_of)
    if not isinstance(ipca,list) or len(ipca)!=2 or ipca[0]!="agrofinbr-ipca-v1" or not isinstance(ipca[1],list) or not 1<=len(ipca[1])<=600:
        raise ValueError("Invalid IPCA index.")
    months=set()
    for row in ipca[1]:
        if not isinstance(row,list) or len(row)!=2:
            raise ValueError("Invalid IPCA row.")
        month,value=row
        if not isinstance(month,str) or not re.fullmatch(r"[0-9]{4}-[0-9]{2}",month):
            raise ValueError("Invalid IPCA month.")
        if not date(1994,7,1)<=date.fromisoformat(month+"-01")<cutoff.replace(day=1) or month in months:
            raise ValueError("Invalid, incomplete or duplicated IPCA month.")
        _price(value)
        months.add(month)
    def safe_json(value):
        body=json.dumps(value,ensure_ascii=True,separators=(",",":")).replace("<",r"\u003c").replace(">",r"\u003e").replace("&",r"\u0026")
        if len(body.encode("utf-8"))>MAX_BYTES:
            raise ValueError("Data exceeds local viewer size limit.")
        return body
    if template.count(MARKER)!=1:
        raise ValueError("Unexpected market page template.")
    output=template.replace(MARKER,"const OFFLINE_HISTORY="+safe_json(history)+",OFFLINE_IPCA="+safe_json(ipca)+";")
    scripts=re.findall(r"<script>([\s\S]*?)</script>",output)
    if len(scripts)!=1:
        raise ValueError("Unexpected script structure.")
    hash_value=base64.b64encode(hashlib.sha256(scripts[0].encode("utf-8")).digest()).decode("ascii")
    output,n=re.subn(r"script-src 'sha256-[^']+'","script-src 'sha256-"+hash_value+"'",output)
    output=output.replace("connect-src 'self'","connect-src 'none'")
    if n!=1 or "connect-src 'none'" not in output:
        raise ValueError("Unexpected browser security policy.")
    return output


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--confirm-local-use",action="store_true",required=True)
    p.add_argument("--output",type=Path,default=Path("mercado-local.html"))
    args=p.parse_args()
    if args.output.exists():
        p.error("Choose an unused output filename; existing files are not overwritten.")
    if args.output.suffix.lower()!=".html":
        p.error("Output must be HTML.")
    history=download_deral()
    ipca=download_ipca()
    html=render_local_market((ROOT/"docs/mercado.html").read_text(encoding="utf-8"),history,ipca)
    with args.output.open("x",encoding="utf-8",newline="\n") as file:
        file.write(html)
    print("Local viewer created:",len(history[1]),"price series,",
          sum(len(s[6]) for s in history[1]),"observations,",len(ipca[1]),"IPCA months.")
    print("Open the HTML in your browser. Do not commit or redistribute it.")


if __name__=="__main__":
    main()
