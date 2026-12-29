"""Local market imports, official SIDRA index and descriptive historical analysis.

No B3 scraping or redistribution. CSV is an explicit, normalized user file,
not an undocumented Conab or B3 export format. DERAL workbook conversion
requires optional xlrd. Imported metadata is a declaration, not authentication.
"""
import calendar
import csv
import io
import json
import math
import re
from collections import defaultdict
from datetime import date
from decimal import Context, Decimal, localcontext
from urllib.request import Request, urlopen
from urllib.parse import urlparse

from .market import (MAX_BYTES, MAX_POINTS, MAX_SERIES, SCHEMA, _date,
                     _price, _today, market_json, summarize_market)
from .project import _local_text

D = Decimal
CSV_HEADER = "product;market;unit;kind;frequency;source;date;price"
B3_CONTRACTS = {
    "BGI": ("boi", "BRL/@"), "CCM": ("milho", "BRL/sc60kg"),
    "SJC": ("soja", "USD/sc60kg"), "SOY": ("soja", "USD/t"),
    "ICF": ("cafe", "USD/sc60kg"), "CNL": ("cafe_robusta", "BRL/sc60kg"),
    "ETH": ("etanol_hidratado", "BRL/m3"),
}
MONTH_CODES = "FGHJKMNQUVXZ"
IPCA_SCHEMA = "agrofinbr-ipca-v1"
SIDRA_URL = "https://apisidra.ibge.gov.br/values/t/1737/n1/all/v/2266/p/all"
DERAL_SHEETS = {
    "SOJA": ("soja", "SOJA", "60 KG", "BRL/sc60kg", "PR"),
    "MILHO": ("milho", "MILHO", "60 KG", "BRL/sc60kg", "PR"),
    "FEIJÃO COR": ("feijao_cores", "FEIJÃO DE COR", "60 KG", "BRL/sc60kg", "PR"),
    "FEIJÃO PRETO": ("feijao_preto", "FEIJÃO PRETO", "60 KG", "BRL/sc60kg", "PR"),
    "ARROZ IRRIGADO": ("arroz", "ARROZ EM CASCA IRRIGADO", "60 KG", "BRL/sc60kg", "PR irrigado"),
    "ARROZ SEQUEIRO": ("arroz", "ARROZ EM CASCA SEQUEIRO", "60 KG", "BRL/sc60kg", "PR sequeiro"),
    "TRIGO": ("trigo", "TRIGO", "60 KG", "BRL/sc60kg", "PR"),
    "BOI GORDO": ("boi", "BOI GORDO", "@", "BRL/@", "PR"),
    "BOI MAGRO": ("boi_magro", "BOI MAGRO P/ ENGORDA", "CB", "BRL/cabeca", "PR"),
    "LEITE": ("leite", "LEITE", "L", "BRL/L", "PR"),
    "CANA-DE-AÇÚCAR": ("cana", "CANA-DE-AÇÚCAR", "T", "BRL/t", "PR"),
    "MANDIOCA": ("mandioca", "MANDIOCA", "T", "BRL/t", "PR"),
    "SUÍNO RAÇA": ("suino", "SUÍNO RAÇA", "KG", "BRL/kg", "PR suino raca"),
    "ALGODÃO": ("algodao_caroco", "ALGODÃO EM CAROÇO", "@", "BRL/@", "PR"),
    "AMENDOIM": ("amendoim", "AMENDOIM EM CASCA", "25 KG", "BRL/25kg", "PR"),
    "CAFÉ BENEFICIADO": ("cafe_beneficiado", "CAFÉ BENEFICIADO PELO PRODUTOR", "60 KG", "BRL/sc60kg", "PR"),
    "CAFÉ EM COCO": ("cafe_coco", "CAFÉ EM COCO", "KG/ RENDA", "BRL/kg_renda", "PR"),
    "AVEIA": ("aveia", "AVEIA", "60 KG", "BRL/sc60kg", "PR"),
    "CENTEIO": ("centeio", "CENTEIO", "60 KG", "BRL/sc60kg", "PR"),
    "BATATA LISA": ("batata_lisa", "BATATA LISA - MUDANÇA DE UNIDADE - 50 PARA 25 KG EM JUL/23", "25 KG", "BRL/25kg", "PR"),
    "BETERRABA": ("beterraba", "BETERRABA", "23 KG", "BRL/23kg", "PR"),
    "CEBOLA": ("cebola", "CEBOLA", "20 KG", "BRL/20kg", "PR"),
    "CENOURA": ("cenoura", "CENOURA", "23 KG", "BRL/23kg", "PR"),
    "CHUCHU": ("chuchu", "CHUCHU", "22 KG", "BRL/22kg", "PR"),
    "COUVE-FLOR": ("couve_flor", "COUVE-FLOR", "DZ", "BRL/dz", "PR"),
    "REPOLHO": ("repolho", "REPOLHO", "28 KG", "BRL/28kg", "PR"),
    "TOMATE": ("tomate", "TOMATE", "23 KG", "BRL/23kg", "PR"),
    "ABACATE": ("abacate", "ABACATE", "20 KG", "BRL/20kg", "PR"),
    "BANANA NANICA CATURRA": ("banana_nanica", "BANANA NANICA/CATURRA", "22 KG", "BRL/22kg", "PR"),
    "ERVA-MATE": ("erva_mate", "ERVA-MATE VERDE", "ARROBA", "BRL/@", "PR"),
    "FUMO ESTUFA": ("fumo_estufa", "FUMO ESTUFA", "@", "BRL/@", "PR"),
    "FUMO GALPÃO": ("fumo_galpao", "FUMO GALPÃO", "@", "BRL/@", "PR"),
    "CASULO DE PRIMEIRA": ("casulo_primeira", "CASULO DE PRIMEIRA", "KG", "BRL/kg", "PR"),
    "FRANGO VIVO": ("frango_vivo", "FRANGO VIVO", "KG", "BRL/kg", "PR"),
    "OVO GRANDE": ("ovo_grande", "OVO GRANDE", "30 DZ", "BRL/30dz", "PR"),
    "OVO MÉDIO": ("ovo_medio", "OVO MÉDIO", "30 DZ", "BRL/30dz", "PR"),
    "VACA EM PÉ": ("vaca_em_pe", "VACA EM PÉ", "@", "BRL/@", "PR"),
}


def b3_contract(ticker):
    m = re.fullmatch(r"(BGI|CCM|SJC|SOY|ICF|CNL|ETH)([FGHJKMNQUVXZ])([0-9]{2})", ticker)
    if not m:
        raise ValueError("Use a specific supported B3 futures ticker, e.g. BGIF27.")
    prefix, month, year = m.groups()
    return prefix, 2000 + int(year), MONTH_CODES.index(month) + 1


def validate_b3_row(product, market, unit, kind, frequency, source, points):
    if (source == "b3") != (kind == "future_settlement"):
        raise ValueError("Future settlement requires B3 source and vice versa.")
    if source != "b3":
        return
    prefix, year, month = b3_contract(market)
    if (product, unit) != B3_CONTRACTS[prefix] or kind != "future_settlement" or frequency != "daily":
        raise ValueError("B3 requires the contract's native unit, product and daily settlement.")
    if any(d[:7] > f"{year:04d}-{month:02d}" or d[:4] < "2000" for d, _ in points):
        raise ValueError("Observation outside the supported contract calendar.")


def normalized_market_csv(text, *, as_of=None):
    """Read an explicit semicolon-delimited, unquoted UTF-8 market CSV."""
    if not isinstance(text, str) or len(text) > MAX_BYTES:
        raise ValueError("Market CSV exceeds 2 MiB.")
    try:
        if len(text.encode("utf-8")) > MAX_BYTES:
            raise ValueError("Market CSV exceeds 2 MiB.")
    except UnicodeEncodeError:
        raise ValueError("Market CSV must be valid UTF-8.") from None
    text = text.removeprefix("\ufeff").replace("\r\n", "\n")
    if any(ord(c) < 32 and c not in "\n\t" or c in "\x7f\x85\u2028\u2029" for c in text):
        raise ValueError("Invalid CSV line endings or control characters.")
    lines = text.split("\n")
    if not lines or lines[0] != CSV_HEADER:
        raise ValueError("Use the documented normalized CSV header.")
    groups = defaultdict(list)
    total = 0
    for line in lines[1:]:
        if not line.strip():
            continue
        if '"' in line:
            raise ValueError("Quoted fields are unsupported in normalized CSV.")
        row = line.split(";")
        if len(row) != 8:
            raise ValueError("Expected eight fields.")
        p,m,u,k,f,s,day,value = (x.strip() for x in row)
        groups[(p,m,u,k,f,s)].append([day, value.replace(",", ".")])
        total += 1
        if total > MAX_POINTS or len(groups) > MAX_SERIES:
            raise ValueError("Market CSV exceeds supported observation or series count.")
    data = [SCHEMA, [[*key, points] for key, points in groups.items()]]
    market_json(data, as_of=as_of)
    for row in data[1]:
        validate_b3_row(*row)
    return data


def deral_partitions(sheet, points):
    """Keep the documented July 2023 potato unit change as separate series.

    All other recognized worksheet units are kept exactly as reported.
    "kg/renda" is an opaque source unit, not a conversion to kilograms.
    """
    product, _, _, canonical, market = DERAL_SHEETS[sheet]
    groups = [(canonical, points)]
    if sheet == "BATATA LISA":
        groups = [("BRL/50kg", [p for p in points if p[0] < "2023-07-01"]),
                  ("BRL/25kg", [p for p in points if p[0] >= "2023-07-01"])]
    return [[product, market, unit, "producer", "monthly", "deral", pts]
            for unit, pts in groups if pts]


def read_deral_history(path):
    """Convert verified worksheets of a locally obtained DERAL XLS.

    Monthly nominal producer prices from the official PR workbook.
    Never converts grades, fills blanks, guesses units or substitutes a
    similarly named product. The file is read-only and not uploaded.
    """
    try:
        import xlrd
    except ImportError:
        raise ValueError("Install optional xlrd==2.0.2 to read the official XLS.") from None
    from pathlib import Path
    p = Path(path)
    if p.suffix.lower() != ".xls" or not p.is_file() or p.stat().st_size > 20*1024*1024:
        raise ValueError("Choose a local DERAL XLS up to 20 MiB.")
    book = xlrd.open_workbook(str(p), on_demand=True)
    rows = []
    try:
        for sheet, (product, title, unit, canonical, market) in DERAL_SHEETS.items():
            s = book.sheet_by_name(sheet)
            norm = lambda v: " ".join(str(v).upper().split())
            if norm(s.cell_value(5,3)) != title:
                raise ValueError("Unexpected DERAL product label: " + sheet)
            if unit not in [norm(s.cell_value(5,c)) for c in range(s.ncols)]:
                raise ValueError("Unexpected DERAL unit: " + sheet)
            if [norm(s.cell_value(7,c)) for c in range(1,14)] != [
                "ANO","JAN","FEV","MAR","ABR","MAI","JUN","JUL","AGO","SET","OUT","NOV","DEZ"]:
                raise ValueError("Unexpected DERAL month layout.")
            pts=[]
            for r in range(8,s.nrows):
                y=s.cell_value(r,1)
                if isinstance(y,str) and re.fullmatch(r"[0-9]{4}",y.strip()):
                    y=int(y)
                if not isinstance(y,(int,float)) or not math.isfinite(y) or int(y)!=y or not 1995<=y<=_today().year:
                    continue
                y=int(y)
                for m in range(1,13):
                    c=s.cell(r,m+1)
                    if c.ctype != xlrd.XL_CELL_NUMBER or not math.isfinite(c.value) or c.value <= 0:
                        continue
                    v=D(str(c.value)).quantize(D("0.000001"))
                    if v <= 0:
                        continue
                    day=date(y,m,calendar.monthrange(y,m)[1]).isoformat()
                    if day > _today().isoformat():
                        continue
                    pts.append([day, format(v,"f").rstrip("0").rstrip(".")])
            if not pts:
                raise ValueError("No valid DERAL observations: "+sheet)
            rows.extend(deral_partitions(sheet, pts))
    finally:
        book.release_resources()
    data=[SCHEMA,rows]
    market_json(data)
    return data


DERAL_URL = "https://www.agricultura.pr.gov.br/system/files/publico/Precos/sh95recebido.xls"


def download_deral():
    """Download the official historical workbook once, convert locally.

    No caching, upload, public redistribution or continuous collection.
    Check source terms; file content never travels to another service.
    """
    from pathlib import Path
    import tempfile
    request=Request(DERAL_URL,headers={"User-Agent":"AgroFinBR public workbook conversion"})
    with urlopen(request,timeout=30) as response:
        endpoint=urlparse(response.geturl())
        if endpoint.scheme!="https" or endpoint.hostname!="www.agricultura.pr.gov.br":
            raise ValueError("Unexpected DERAL redirect.")
        raw=response.read(20*1024*1024+1)
    if len(raw)>20*1024*1024 or not raw.startswith(bytes.fromhex("d0cf11e0a1b11ae1")):
        raise ValueError("Unexpected XLS response.")
    with tempfile.TemporaryDirectory() as tmp:
        path=Path(tmp)/"historico.xls"
        path.write_bytes(raw)
        return read_deral_history(path)


def ipca_from_sidra(raw, *, as_of=None):
    """Normalize table 1737 variable 2266, Brazil, monthly index."""
    cutoff=_today() if as_of is None else _date(as_of)
    if not isinstance(raw,list) or len(raw)<2 or len(raw)>1000 or not isinstance(raw[0],dict):
        raise ValueError("Unexpected SIDRA response.")
    header=raw[0]
    if header.get("D2C")!="Variável (Código)" or header.get("D3C")!="Mês (Código)" or header.get("D1C")!="Brasil (Código)":
        raise ValueError("Unexpected SIDRA dimensions.")
    values={}
    seen=set()
    for r in raw[1:]:
        if not isinstance(r,dict) or r.get("D1C")!="1" or r.get("D2C")!="2266":
            raise ValueError("Unexpected SIDRA territory/variable.")
        # Older normalized extracts omit MC/NC. Full SIDRA responses must
        # preserve both codes whenever the corresponding column is present.
        for key, expected in (("MC", "30"), ("NC", "1")):
            if (key in header or key in r) and r.get(key) != expected:
                raise ValueError("Expected Brazil and IPCA number index metadata.")
        m=r.get("D3C","")
        if not isinstance(m,str) or not re.fullmatch(r"[0-9]{6}",m):
            raise ValueError("Invalid IPCA period.")
        month=m[:4]+"-"+m[4:]
        date.fromisoformat(month+"-01")
        if month < "1994-07":
            continue
        if month in seen:
            raise ValueError("Duplicated IPCA month, including missing observations.")
        seen.add(month)
        v=r.get("V")
        # SIDRA uses non-numeric symbols for unavailable observations.
        # Never fill these months or treat them as zero.
        if v in ("...", "..", "-", "X", "x", "", None):
            continue
        if month >= cutoff.strftime("%Y-%m") or month in values:
            raise ValueError("Future, incomplete or duplicated IPCA month.")
        if not isinstance(v,str):
            raise ValueError("Unexpected SIDRA index type.")
        v=v.replace(",",".")
        if not re.fullmatch(r"[0-9]{1,9}(?:\.[0-9]{1,16})?",v):
            raise ValueError("Unexpected SIDRA index format at "+month)
        index=D(v).quantize(D("0.000001"), context=Context(prec=28))
        v=format(index,"f").rstrip("0").rstrip(".")
        _price(v)
        values[month]=v
    if not values:
        raise ValueError("No post-Real IPCA observations.")
    return [IPCA_SCHEMA,[[m,v] for m,v in sorted(values.items())]]


def download_ipca():
    """Single explicit public IBGE API request; no property data or telemetry."""
    request=Request(SIDRA_URL,headers={"User-Agent":"AgroFinBR public IPCA query"})
    with urlopen(request,timeout=30) as response:
        endpoint=urlparse(response.geturl())
        if endpoint.scheme!="https" or endpoint.hostname!="apisidra.ibge.gov.br":
            raise ValueError("Unexpected SIDRA redirect.")
        raw=response.read(MAX_BYTES+1)
    if len(raw)>MAX_BYTES:
        raise ValueError("SIDRA response exceeds size limit.")
    rows = json.loads(raw)
    if not (isinstance(rows, list) and rows and isinstance(rows[0], dict)
            and {"MC", "NC"} <= rows[0].keys()):
        raise ValueError("Missing SIDRA unit or geographic level.")
    return ipca_from_sidra(rows)


def real_prices(points, indices, reference_month):
    """Restate price levels (BRL) to purchasing power of reference month.

    Monthly index ratio I_ref/I_observation, not the IBGE interval calculator
    convention of taking the preceding month's index. Missing index months
    return None and are never extrapolated.
    """
    if reference_month not in indices:
        raise ValueError("Reference month has no IPCA index; choose an available month.")
    ref=_price(indices[reference_month])
    with localcontext() as ctx:
        ctx.prec=40
        return [[day, _price(value)*ref/_price(indices[day[:7]])
                 if day[:7] in indices and day[:7] >= "1994-07" else None]
                for day,value in points]


def seasonal_profile(points):
    """Equal-year weighted monthly level relative to each year's mean.

    Only years with observations in all 12 months. Monthly arithmetic means
    can still be based on incomplete daily/weekly samples. Descriptive,
    not predictive; does not imply a biological cycle or inflation correction.
    """
    groups=defaultdict(lambda:defaultdict(list))
    for day,value in points:
        d=_date(day)
        groups[d.year][d.month].append(_price(value))
    output=[[] for _ in range(12)]
    with localcontext() as ctx:
        ctx.prec=40
        for year,months in sorted(groups.items()):
            if len(months)!=12:
                continue
            means=[sum(months[m],D(0))/len(months[m]) for m in range(1,13)]
            level=sum(means,D(0))/12
            for m,v in enumerate(means):
                output[m].append(v/level*100)
        return tuple((m+1,len(v),sum(v,D(0))/len(v) if v else None) for m,v in enumerate(output))
