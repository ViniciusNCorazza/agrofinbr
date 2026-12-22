"""Versioned, local multi-period planning files and cash-credit reports.

The project format intentionally uses fixed-length arrays and decimal
strings only. It has no arbitrary object keys, personal labels, executable
content, automatic persistence, or source URLs supplied by the user.
"""
from dataclasses import dataclass
from decimal import Decimal, localcontext, ROUND_HALF_UP
from datetime import date
import json
import re
from pathlib import Path
from .cashflow import CashMonth, liquidity_stress, LiquidityReport
from .budget_io import budget_csv, FIELDS

D = Decimal
SCHEMA_V1 = "agrofinbr-project-v1"
SCHEMA_V2 = "agrofinbr-project-v2"
SCHEMA = SCHEMA_V2
MAX_PROJECT_BYTES = 262144
MAX_PERIODS = 6
MAX_COMPONENTS = 16
MAX_REFERENCES = 24
SCOPES = {"activity": (0, 1), "credit": (4, 5), "other": (2, 3),
          "general": tuple(range(6))}
CONAB_COLUMNS = ("fonte","produto","safra","uf","produtividade","levantamento","data_publicacao")
UFS = frozenset("AC AL AP AM BA CE DF ES GO MA MT MS MG PA PB PR PE PI RJ RN RS RO RR SC SP SE TO".split())


def _arr(v,n=None):
    if not isinstance(v,list) or (n is not None and len(v)!=n):
        raise ValueError("Unexpected project array shape.")
    return v


def _pattern(v,pattern):
    if not isinstance(v,str) or not re.fullmatch(pattern,v):
        raise ValueError("Invalid project identifier or decimal format.")
    return v


def _money(v):
    _pattern(v,r"[0-9]{1,13}\.[0-9]{2}")
    d=D(v)
    if d>D("1e12"):
        raise ValueError("Cash amount exceeds 1e12.")
    return d


def _shock(v):
    _pattern(v,r"-?[0-9]{1,4}\.[0-9]{2}")
    d=D(v)
    if not -100<=d<=1000:
        raise ValueError("Shock outside -100% to 1000%.")
    return d


def _period(v):
    _pattern(v,r"(?:19[0-9]{2}|20[0-9]{2}|21[0-9]{2})-(?:0[1-9]|1[0-2])")
    return v


def _code(v):
    return _pattern(v,r"[a-z][a-z0-9_]{0,23}")


@dataclass(frozen=True)
class ConabReference:
    product: str
    season: str
    uf: str
    yield_kg_ha: Decimal
    survey: int
    publication_date: str
    source: str = "CONAB via agrobr"


def _reference(row):
    source, product, season, uf, productivity, survey, publication = _arr(row,7)
    if source!="conab" or not isinstance(uf,str) or uf not in UFS:
        raise ValueError("Only CONAB state survey references are supported.")
    _code(product)
    _pattern(season,r"(?:19[0-9]{2}|20[0-9]{2}|21[0-9]{2})/[0-9]{2}")
    if (int(season[:4])+1)%100 != int(season[-2:]):
        raise ValueError("Invalid crop season.")
    _pattern(productivity,r"[0-9]{1,7}(?:\.[0-9]{1,6})?")
    y=D(productivity)
    if not 0<y<=1000000:
        raise ValueError("Missing, zero or unsupported reference productivity.")
    _pattern(survey,r"(?:[1-9]|1[0-2])")
    _pattern(publication,r"[0-9]{4}-[0-9]{2}-[0-9]{2}")
    date.fromisoformat(publication)
    return ConabReference(product,season,uf,y,int(survey),publication)


def parse_agrobr_conab_csv(text):
    """Read the selected columns from a locally exported agrobr CONAB survey.

    This deliberately accepts only state-level survey records with complete
    publication provenance, not historical-series rows with null dates.
    No network call, data imputation, source licensing or quote inference.
    """
    if not isinstance(text,str) or len(text)>32768 or len(text.encode("utf-8"))>32768:
        raise ValueError("Reference CSV exceeds 32 KiB.")
    lines=text.removeprefix("\ufeff").replace("\r\n","\n").split("\n")
    if lines[-1]=="":
        lines.pop()
    if not 2<=len(lines)<=MAX_REFERENCES+1 or lines[0]!=",".join(CONAB_COLUMNS):
        raise ValueError("Unexpected CONAB CSV header or row count.")
    refs=tuple(_reference(line.split(",")) for line in lines[1:])
    _unique_refs(refs)
    return refs


def _unique_refs(refs):
    keys=[(r.product,r.season,r.uf) for r in refs]
    if len(set(keys))!=len(keys):
        raise ValueError("Choose only one survey revision per product, season and state.")


@dataclass(frozen=True)
class Component:
    code: str
    scope: str
    months: tuple[CashMonth,...]
    future_debt_service: Decimal | None = None


@dataclass(frozen=True)
class PeriodReport:
    start: str
    components: tuple[Component,...]
    base: LiquidityReport
    stress: LiquidityReport
    known_future_debt_service: Decimal
    unknown_future_debt_components: tuple[str, ...]


@dataclass(frozen=True)
class ProjectReport:
    periods: tuple[PeriodReport,...]
    references: tuple[ConabReference,...]


def _component(row, schema):
    values = _arr(row,3 if schema==SCHEMA_V1 else 4)
    code,scope,months=values[:3]
    _code(code)
    if not isinstance(scope,str) or scope not in SCOPES:
        raise ValueError("Unknown component scope.")
    out=[]
    for m in _arr(months,12):
        values=[_money(v) for v in _arr(m,6)]
        if any(v!=0 for i,v in enumerate(values) if i not in SCOPES[scope]):
            raise ValueError("Component contains amounts outside its scope.")
        out.append(CashMonth(*values))
    tail=row[3] if schema==SCHEMA_V2 else ""
    if not isinstance(tail,str):
        raise ValueError("Future debt service must be a decimal string or empty (unknown).")
    if tail and scope not in ("credit","general"):
        raise ValueError("Future debt service is only valid for credit/general components.")
    return Component(code,scope,tuple(out),_money(tail) if tail else None)


def analyze_project(data):
    """Recalculate all periods; no saved derived values are trusted.

    All periods are separate 12-month budgets with independent opening
    cash, reserve and deterministic shocks. Components have unique generic
    codes within a period and are summed in exact cents. The same code can
    be used in a different period. No automatic carry-forward, inflation
    correction, internal-transfer elimination, or bank approval inference.
    V2 records explicitly declared payments beyond the horizon, without
    counting them in 12-month liquidity. Missing (including V1) is unknown,
    never assumed to be zero. This is not outstanding principal.
    """
    tag,periods,refs=_arr(data,3)
    if tag not in (SCHEMA_V1,SCHEMA_V2) or not 1<=len(_arr(periods))<=MAX_PERIODS or len(_arr(refs))>MAX_REFERENCES:
        raise ValueError("Unsupported schema or project size.")
    references=tuple(_reference(r) for r in refs)
    _unique_refs(references)
    reports=[]
    starts=set()
    with localcontext() as ctx:
        ctx.prec=40
        for item in periods:
            start,opening,reserve,rs,cs,rows=_arr(item,6)
            _period(start)
            if start in starts:
                raise ValueError("Duplicate period start.")
            starts.add(start)
            opening,reserve,rs,cs=_money(opening),_money(reserve),_shock(rs),_shock(cs)
            if len(_arr(rows))>MAX_COMPONENTS:
                raise ValueError("Too many components in one period.")
            parts=tuple(_component(r,tag) for r in rows)
            if len({x.code for x in parts})!=len(parts):
                raise ValueError("Duplicate component code.")
            combined=tuple(CashMonth(*(sum((getattr(part.months[i],field) for part in parts),D(0))
                                      for field in FIELDS)) for i in range(12))
            # Enforce interoperability of aggregated monthly amounts.
            budget_csv(combined)
            scenarios=liquidity_stress(combined,opening,reserve,
                                        receipts_change_pct=rs,operating_costs_change_pct=cs)
            debt_parts = tuple(p for p in parts if p.scope in ("credit","general"))
            known = sum((p.future_debt_service for p in debt_parts
                         if p.future_debt_service is not None),D(0))
            unknown = tuple(p.code for p in debt_parts if p.future_debt_service is None)
            reports.append(PeriodReport(start,parts,scenarios["base"],scenarios["stress"],known,unknown))
    return ProjectReport(tuple(sorted(reports,key=lambda r:r.start)),references)


def _reject(v):
    raise ValueError("Project must use only arrays and strings.")


def parse_project_json(text):
    if not isinstance(text,str) or len(text)>MAX_PROJECT_BYTES:
        raise ValueError("Project exceeds 256 KiB.")
    try:
        if len(text.encode("utf-8"))>MAX_PROJECT_BYTES:
            raise ValueError("Project exceeds 256 KiB.")
        data=json.loads(text.removeprefix("\ufeff"),object_pairs_hook=_reject,
                        parse_int=_reject,parse_float=_reject,parse_constant=_reject)
        analyze_project(data)
        return data
    except (TypeError,ValueError,RecursionError,UnicodeError):
        raise ValueError("Invalid project JSON; check version, amounts, scopes and unique codes.") from None


def _local_text(path,limit):
    try:
        p=Path(path)
        if not p.is_file():
            raise ValueError("Expected regular file.")
        with p.open("rb") as f:
            data=f.read(limit+1)
        if len(data)>limit:
            raise ValueError("File too large.")
        return data.decode("utf-8-sig")
    except (OSError,ValueError,TypeError):
        raise ValueError("Unable to read selected local file.") from None


def read_project(path):
    return parse_project_json(_local_text(path,MAX_PROJECT_BYTES))


def read_agrobr_conab_csv(path):
    return parse_agrobr_conab_csv(_local_text(path,32768))


def project_json(data):
    analyze_project(data)
    out=json.dumps(data,ensure_ascii=True,separators=(",",":"))+"\n"
    if len(out.encode("utf-8"))>MAX_PROJECT_BYTES:
        raise ValueError("Project exceeds 256 KiB.")
    return out


ACTIVITY_SCHEMA = "agrofinbr-activity-v1"
ACTIVITY_ORIGINS = ("safra", "corte", "leite", "leite_detalhado")


def apply_activity(data, start, text, *, suffix="", replace=False):
    """Copy a dated BRL activity into one period. Never change debt or openings."""
    _period(start)
    if not isinstance(replace, bool):
        raise ValueError("replace must be boolean.")
    _pattern(suffix, r"[a-z0-9]{0,8}")
    if not isinstance(text, str) or len(text) > 4096 or len(text.encode()) > 4096:
        raise ValueError("Activity file exceeds 4 KiB.")
    try:
        value = json.loads(text.removeprefix("\ufeff"), object_pairs_hook=_reject,
                           parse_int=_reject, parse_float=_reject, parse_constant=_reject)
    except (ValueError, RecursionError):
        raise ValueError("Invalid activity JSON.") from None
    tag, origin, currency, months = _arr(value, 4)
    if tag != ACTIVITY_SCHEMA or origin not in ACTIVITY_ORIGINS or currency != "BRL":
        raise ValueError("Invalid activity version, origin or currency.")
    code = origin + ("_" + suffix if suffix else "")
    out = parse_project_json(project_json(data))
    period = next((p for p in out[1] if p[0] == start), None)
    if period is None:
        raise ValueError("Select an existing project period.")
    rows = []
    year, month = map(int, start.split("-"))
    for i, values in enumerate(_arr(months, 12)):
        date_label, receipts, expenses = _arr(values, 3)
        carry, index = divmod(month - 1 + i, 12)
        if date_label != f"{year + carry:04d}-{index + 1:02d}":
            raise ValueError("Activity months must match the selected period in order.")
        _money(receipts)
        _money(expenses)
        rows.append([receipts, expenses] + ["0.00"] * 4)
    part = [code, "activity", rows] + ([""] if out[0] == SCHEMA_V2 else [])
    for i, old in enumerate(period[5]):
        if old[0] == code:
            if old[1] != "activity" or not replace:
                raise ValueError("Code already in use. Only an activity may be explicitly replaced.")
            period[5][i] = part
            break
    else:
        period[5].append(part)
    project_json(out)  # Recheck aggregate limits and serialized size before returning.
    return out


@dataclass(frozen=True)
class ActivityImpact:
    code: str
    operating_net: Decimal
    reserve_gap_without: Decimal
    reserve_relief: Decimal
    maximum_receipts_drop_pct: Decimal | None


def activity_impacts(period: PeriodReport) -> tuple[ActivityImpact, ...]:
    """One activity at a time, holding every other flow and debt service fixed.

    Positive relief means including this activity reduces the peak reserve gap.
    A drop is undefined if the base misses the reserve or the activity has no sales.
    """
    if not isinstance(period, PeriodReport):
        raise ValueError("Expected a confirmed project period.")
    base = period.base
    results = []
    with localcontext() as ctx:
        ctx.prec = 40
        for part in period.components:
            if part.scope != "activity":
                continue
            sales = sum(m.receipts for m in part.months)
            costs = sum(m.operating_costs for m in part.months)
            if not sales and not costs:
                continue
            cumulative = D(0)
            minimum = base.opening_cash
            for month, own in zip(base.rows, part.months):
                cumulative += own.receipts - own.operating_costs
                minimum = min(minimum, month.closing_cash - cumulative)
            without = max(D(0), base.minimum_reserve - minimum)
            threshold = None
            if sales and base.maximum_reserve_shortfall == 0:
                # Test lost cash against actual monthly headroom, rounding the
                # *remaining* receipt to cents, just like a price-only shock.
                low, high = 0, 10001
                while high - low > 1:
                    mid = (low + high) // 2
                    loss = D(0)
                    for month, own in zip(base.rows, part.months):
                        retained = (own.receipts * (10000 - mid) / 10000).quantize(
                            D("0.01"), rounding=ROUND_HALF_UP)
                        loss += own.receipts - retained
                        if month.closing_cash - loss < base.minimum_reserve:
                            high = mid
                            break
                    else:
                        low = mid
                threshold = D(low) / 100
            results.append(ActivityImpact(part.code, sales - costs, without,
                                          without - base.maximum_reserve_shortfall, threshold))
    return tuple(results)


def project_budget(data,start):
    r=next((r for r in analyze_project(data).periods if r.start==start),None)
    if r is None:
        raise ValueError("Period not found.")
    return tuple(CashMonth(*(getattr(row,k) for k in FIELDS)) for row in r.base.rows)


def fetch_agrobr_conab(product, season, uf, survey):
    """Explicit optional public CONAB query via installed agrobr.sync.conab.

    Requests only public dimensions, a specific survey and a single UF.
    Never loads a project or sends its data. No auto-install, implicit
    fallback to another provider, or imputation. Third-party code may
    have its own network/cache/logging behavior. Consult its terms.
    """
    _code(product)
    _pattern(season,r"(?:19[0-9]{2}|20[0-9]{2}|21[0-9]{2})/[0-9]{2}")
    if (int(season[:4])+1)%100!=int(season[-2:]) or not isinstance(uf,str) or uf not in UFS:
        raise ValueError("Use a valid biennial season and state UF.")
    if isinstance(survey,bool) or not isinstance(survey,int) or not 1<=survey<=12:
        raise ValueError("Choose an explicit survey number from 1 to 12.")
    try:
        from agrobr.sync import conab
    except ImportError:
        raise ValueError("Optional agrobr is not available; install it separately or import a local CSV.") from None
    try:
        df=conab.safras(product,safra=season,uf=uf,levantamento=survey,
                       as_polars=False,return_meta=False)
        if len(df)>100:
            raise ValueError("Too many source rows.")
        records=df.to_dict(orient="records")
        selected=[r for r in records if (r["produto"],r["safra"],r["uf"])==(product,season,uf)]
        if len(selected)!=1:
            raise ValueError("Expected one matching state survey row.")
        row=selected[0]
        source=getattr(row["fonte"],"value",row["fonte"])
        value=D(str(row["produtividade"]))
        edition=D(str(row["levantamento"]))
        if not value.is_finite() or not edition.is_finite() or edition!=survey:
            raise ValueError("Incomplete or mismatched source row.")
        if not 0<value<=1000000:
            raise ValueError("Unsupported productivity.")
        with localcontext() as ctx:
            ctx.prec=40
            canonical=value.quantize(D(".000001"))
            if canonical!=value:
                raise ValueError("Unsupported productivity precision.")
        publication=row["data_publicacao"]
        if hasattr(publication,"date"):
            publication=publication.date()
        reference=_reference([source,product,season,uf,format(canonical,"f"),
                              str(survey),str(publication)])
        return reference
    except Exception:
        # Never echo third-party exception payloads or credentials.
        # A missing/incomplete result is not converted into a zero.
        raise ValueError("CONAB query failed or returned an unsupported/incomplete survey row.") from None


def conab_reference_csv(references):
    """Export validated survey references to the project's narrow CSV."""
    if not isinstance(references,(tuple,list)) or not 1<=len(references)<=MAX_REFERENCES:
        raise ValueError("Provide 1 to 24 CONAB references.")
    rows=[]
    for r in references:
        if not isinstance(r,ConabReference):
            raise ValueError("Expected CONAB references.")
        row=["conab",r.product,r.season,r.uf,format(r.yield_kg_ha,"f"),
             str(r.survey),r.publication_date]
        _reference(row)
        if r.source!="CONAB via agrobr":
            raise ValueError("Unexpected provenance.")
        rows.append(",".join(row))
    _unique_refs(references)
    return ",".join(CONAB_COLUMNS)+"\n"+"\n".join(rows)+"\n"
