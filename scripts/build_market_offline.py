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
SCRIPT = re.compile(r"<script>([\s\S]*?)</script>")
POLICY = re.compile(r'<meta http-equiv="Content-Security-Policy" content="([^"]+)">')
# Only the reviewed navigation helper may accompany the original model.
# Do not authorize arbitrary extra scripts from a modified template.
SKIP_HASH = "'sha256-Qhwoc8kYBqzIVmq4t4tOgKcULtYHIt81HxuD2334f7g='"


def script_hash(script):
    return "'sha256-"+base64.b64encode(hashlib.sha256(script.encode("utf-8")).digest()).decode("ascii")+"'"


def template_contract(template):
    scripts=SCRIPT.findall(template)
    if (len(scripts) not in (1,2) or len(re.findall(r"<script\b",template,re.I))!=len(scripts)
            or template.count(MARKER)!=1 or scripts[0].count(MARKER)!=1):
        raise ValueError("Unexpected script structure.")
    hashes=[script_hash(s) for s in scripts]
    if len(hashes)==2 and hashes[1]!=SKIP_HASH:
        raise ValueError("Unexpected auxiliary script.")
    if len(set(hashes))!=len(hashes):
        raise ValueError("Duplicate script identity.")
    matches=list(POLICY.finditer(template))
    if len(matches)!=1 or len(re.findall(r'http-equiv\s*=\s*["\']?content-security-policy\b',template,re.I))!=1:
        raise ValueError("Unexpected browser security policy.")
    match=matches[0]
    tokens=[x.strip().split() for x in match.group(1).split(";") if x.strip()]
    policy={row[0]:row[1:] for row in tokens}
    expected={"default-src":["'none'"],"script-src":hashes,
              "style-src":["'unsafe-inline'"],"connect-src":["'self'"],
              "object-src":["'none'"],"base-uri":["'none'"],"form-action":["'none'"]}
    if len(tokens)!=len(policy) or policy!=expected:
        raise ValueError("Unexpected browser security policy or script digest.")
    return scripts,hashes,match,policy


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
    scripts,hashes,match,policy=template_contract(template)
    model=scripts[0].replace(MARKER,"const OFFLINE_HISTORY="+safe_json(history)+",OFFLINE_IPCA="+safe_json(ipca)+";")
    policy["script-src"]=[script_hash(model),*hashes[1:]]
    policy["connect-src"]=["'none'"]
    content="; ".join(" ".join((key,*values)) for key,values in policy.items())
    output=template[:match.start(1)]+content+template[match.end(1):]
    output=SCRIPT.sub(lambda m: "<script>"+model+"</script>" if m.group(1)==scripts[0] else m.group(0),output)
    if SCRIPT.findall(output)!=[model,*scripts[1:]]:
        raise ValueError("Unexpected generated script structure.")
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
