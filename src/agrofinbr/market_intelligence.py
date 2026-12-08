"""Observed trade ratios and cattle slaughter evidence; no forecasts."""
from collections import defaultdict
from dataclasses import dataclass
from decimal import Decimal, localcontext
import re
from .market import summarize_market, _today, _date

D=Decimal
SCHEMA="agrofinbr-slaughter-v1"
CATEGORIES=("992","56","111735")

def trade_ratio(data,numerator,denominator,*,as_of=None):
    """Native denominator units purchasable with one numerator unit.
    Require exact common date, same market, source, frequency, level and BRL.
    """
    reports=summarize_market(data,as_of=as_of)
    if any(type(i) is not int or not 0<=i<len(reports) for i in (numerator,denominator)) or numerator==denominator:
        raise ValueError("Choose distinct series.")
    a,b=(data[1][i] for i in (numerator,denominator))
    if a[0]==b[0] or a[1]!=b[1] or a[3:6]!=b[3:6] or a[3] not in ("producer","physical_indicator","local") or not all(r[2].startswith("BRL/") for r in (a,b)):
        raise ValueError("Use distinct BRL physical products of the same market, level, frequency and source.")
    left,right=dict(a[6]),dict(b[6])
    with localcontext() as ctx:
        ctx.prec=40
        return tuple((day,D(left[day])/D(right[day])) for day in sorted(left.keys()&right.keys()))

def _quarter(s):
    if not isinstance(s,str) or not re.fullmatch(r"(?:19[9][7-9]|20[0-9]{2})-Q[1-4]",s):
        raise ValueError("Invalid quarter.")
    return int(s[:4])*4+int(s[-1])-1

def _head(s):
    if not isinstance(s,str) or not re.fullmatch(r"[0-9]{1,10}",s):
        raise ValueError("Invalid headcount.")
    return int(s)

@dataclass(frozen=True)
class SlaughterQuarter:
    quarter:str
    total:int
    cows:int
    heifers:int
    share_pct:Decimal
    yoy_share_pp:Decimal|None
    rolling_share_pct:Decimal|None
    rolling_yoy_share_pp:Decimal|None

def slaughter_indicators(data,*,as_of=None):
    cutoff=_today() if as_of is None else _date(as_of)
    if not isinstance(data,list) or len(data)!=2 or data[0]!=SCHEMA or not isinstance(data[1],list) or not 1<=len(data[1])<=500:
        raise ValueError("Invalid cattle history.")
    current=cutoff.year*4+(cutoff.month-1)//3
    by={}
    for r in data[1]:
        if not isinstance(r,list) or len(r)!=4:raise ValueError("Invalid cattle row.")
        q,t,c,h=r;k=_quarter(q);t,c,h=map(_head,(t,c,h))
        if k>=current or k in by or t<=0 or c+h>t:raise ValueError("Future, duplicate or impossible cattle row.")
        by[k]=(q,t,c,h)
    with localcontext() as ctx:
        ctx.prec=40
        def share(t,c,h):return D(c+h)*100/D(t)
        def rolling(k):
            rows=[by.get(j) for j in range(k-3,k+1)]
            if any(x is None for x in rows):return None
            return share(*(sum(x[i] for x in rows) for i in (1,2,3)))
        out=[]
        for k,(q,t,c,h) in sorted(by.items()):
            s=share(t,c,h);old=by.get(k-4);r=rolling(k);prior=rolling(k-4)
            out.append(SlaughterQuarter(q,t,c,h,s,s-share(*old[1:]) if old else None,r,r-prior if r is not None and prior is not None else None))
        return tuple(out)

def normalize_slaughter(raw,*,as_of=None):
    """IBGE SIDRA table 1092: total quarter, all inspections, Brazil."""
    if not isinstance(raw,list) or not 1<len(raw)<=1000 or not isinstance(raw[0],dict):raise ValueError("Unexpected SIDRA response.")
    names=["Brasil","Variável","Trimestre","Referência temporal","Tipo de rebanho bovino","Tipo de inspeção"]
    if any(raw[0].get(f"D{i}C")!=n+" (Código)" for i,n in enumerate(names,1)):raise ValueError("Unexpected SIDRA dimensions.")
    rows=defaultdict(dict)
    for r in raw[1:]:
        if not isinstance(r,dict) or any(r.get(k)!=v for k,v in {"D1C":"1","D2C":"284","D4C":"115236","D6C":"118225","MC":"24"}.items()):raise ValueError("Unexpected SIDRA metadata.")
        q=r.get("D3C","")
        if not re.fullmatch(r"[0-9]{4}0[1-4]",q):raise ValueError("Invalid quarter code.")
        q=q[:4]+"-Q"+q[-1];_quarter(q);c=r.get("D5C")
        if c not in CATEGORIES or c in rows[q]:raise ValueError("Unexpected or repeated category.")
        v=r.get("V");rows[q][c]=None if v in ("...","..","-","X","x",None,"") else _head(v)
    out=[SCHEMA,[[q,*[str(rows[q][c]) for c in CATEGORIES]] for q in sorted(rows) if all(rows[q].get(c) is not None for c in CATEGORIES)]]
    slaughter_indicators(out,as_of=as_of)
    return out
