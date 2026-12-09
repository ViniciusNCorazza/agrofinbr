"""Explicit local dated debt schedules for multi-period project planning."""
from copy import deepcopy
from decimal import Decimal, ROUND_HALF_UP, localcontext
from pathlib import Path
from .project import (_period, _code, _money, _local_text, analyze_project,
                      SCHEMA_V1, SCHEMA_V2)
from .seasonal_credit import SeasonalCredit

D=Decimal
HEADER="mes,servico_divida,financiamentos_aportes"
MAX_BYTES=32768


def _index(s):
    _period(s)
    return int(s[:4])*12+int(s[5:])-1


def _label(n):
    s=f"{n//12:04d}-{n%12+1:02d}"
    _period(s)
    return s


def _format(x):
    with localcontext() as ctx:
        ctx.prec=40
        return format(x.quantize(D(".01"),rounding=ROUND_HALF_UP),".2f")


def parse_debt_schedule(text):
    """Consecutive calendar months, exact cents, at most 600 rows.

    No formulas, arbitrary labels, private identifiers or implicit dates.
    """
    if not isinstance(text, str) or len(text) > MAX_BYTES:
        raise ValueError("Debt schedule exceeds 32 KiB.")
    try:
        if len(text.encode("utf-8")) > MAX_BYTES:
            raise ValueError("Debt schedule exceeds 32 KiB.")
    except UnicodeEncodeError:
        raise ValueError("Debt schedule must be valid UTF-8.") from None
    cleaned = text.removeprefix("\ufeff").replace("\r\n", "\n")
    if "\r" in cleaned or "\x00" in cleaned:
        raise ValueError("Invalid debt schedule line endings or control characters.")
    lines = cleaned.split("\n")
    if lines[-1]=="":
        lines.pop()
    if not 2<=len(lines)<=601 or lines[0]!=HEADER:
        raise ValueError("Expected dated debt schedule CSV.")
    out=[]
    for line in lines[1:]:
        parts=line.split(",")
        if len(parts)!=3:
            raise ValueError("Invalid debt schedule row.")
        month,paid,funded=parts
        idx=_index(month)
        if out and idx!=out[-1][0]+1:
            raise ValueError("Schedule months must be consecutive.")
        out.append((idx,_money(paid),_money(funded)))
    return tuple(out)


def seasonal_schedule_csv(report, release_start, *, include_disbursement):
    """Export all relative payments to calendar months (month 1 = release month).

    Round each simulated payment to cents. Preserve original contractual
    schedules separately. Only the new loan's release is an inflow.
    """
    if not isinstance(report,SeasonalCredit) or not isinstance(include_disbursement,bool):
        raise ValueError("Expected seasonal credit and explicit release choice.")
    start=_index(release_start)
    if not report.payments or not 1<=report.payments[-1].month<=600:
        raise ValueError("Invalid schedule length.")
    count=report.payments[-1].month
    rows=[[D(0),D(0)] for _ in range(count)]
    if include_disbursement:
        rows[0][1]=report.principal
    for p in report.payments:
        if not isinstance(p.month,int) or not 1<=p.month<=count:
            raise ValueError("Invalid payment month.")
        rows[p.month-1][0]+=p.payment
    text=HEADER+"\n"+"\n".join(
        f"{_label(start+i)},{_format(a)},{_format(b)}" for i,(a,b) in enumerate(rows))+"\n"
    parse_debt_schedule(text)
    return text


def apply_debt_schedule(data, code, text):
    """Replace one credit code across all contiguous project periods.

    Existing starts must be contiguous nonoverlapping 12-month periods.
    The schedule starts inside the modeled horizon. No pre-horizon
    obligations are silently discarded; future funding is rejected.
    Include all post-horizon payments in declared totals, but not cash.
    Existing same-code noncredit components are rejected. Other components
    and opening balances remain untouched. The original schedule is not
    embedded in the project; retain it as a separate private file.
    """
    analyze_project(data)
    _code(code)
    schedule=parse_debt_schedule(text)
    next_=deepcopy(data)
    if next_[0]==SCHEMA_V1:
        next_[0]=SCHEMA_V2
        for p in next_[1]:
            for part in p[5]:
                part.append("")
    periods=sorted(next_[1],key=lambda p:p[0])
    starts=[_index(p[0]) for p in periods]
    first,end=starts[0],starts[-1]+12
    if any(b-a!=12 for a,b in zip(starts,starts[1:])):
        raise ValueError("Debt integration requires contiguous, nonoverlapping periods.")
    if not first<=schedule[0][0]<end or any(f and m>=end for m,_,f in schedule):
        raise ValueError("Schedule starts outside horizon or contains future funding.")
    with localcontext() as ctx:
        ctx.prec=40
        for p,start in zip(periods,starts):
            rows=[["0.00"]*6 for _ in range(12)]
            tail=D(0)
            for m,payment,funding in schedule:
                if start<=m<start+12:
                    rows[m-start][4]=_format(payment)
                    rows[m-start][5]=_format(funding)
                elif m>=start+12:
                    tail+=payment
            part=[code,"credit",rows,_format(tail)]
            matches=[i for i,x in enumerate(p[5]) if x[0]==code]
            if matches:
                i=matches[0]
                if p[5][i][1]!="credit":
                    raise ValueError("Code belongs to a noncredit component.")
                p[5][i]=part
            else:
                p[5].append(part)
    analyze_project(next_)
    return next_


def read_debt_schedule(path):
    return _local_text(path,MAX_BYTES)
