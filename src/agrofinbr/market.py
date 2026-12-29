"""Validated local price series, with explicit optional CEPEA acquisition.

Prices are observations, not valuations, forecasts or trade recommendations.
Third-party data terms are not replaced by the package's MIT license.
No prices are embedded in the Python distribution.
"""
from dataclasses import dataclass
from datetime import date, datetime, timezone, timedelta
from decimal import Decimal, localcontext
import json
import re
from .project import _local_text

SCHEMA = "agrofinbr-market-v1"
MAX_BYTES = 2 * 1024 * 1024
MAX_SERIES = 400
MAX_POINTS = 30000
CATALOG = {
    "boi": "Boi gordo",
    "bezerro": "Bezerro",
    "boi_magro": "Boi magro",
    "leite": "Leite ao produtor",
    "milho": "Milho",
    "soja": "Soja",
    "soja_parana": "Soja Paraná",
    "cafe": "Café arábica",
    "cafe_robusta": "Café conilon/robusta",
    "algodao": "Algodão",
    "arroz": "Arroz",
    "trigo": "Trigo",
    "feijao_preto": "Feijão preto",
    "feijao_cores": "Feijão cores",
    "mandioca": "Raiz de mandioca",
    "sorgo": "Sorgo",
    "cana": "Cana-de-açúcar",
    "acucar": "Açúcar cristal",
    "acucar_refinado": "Açúcar refinado",
    "etanol_hidratado": "Etanol hidratado",
    "etanol_anidro": "Etanol anidro",
    "suino": "Suíno vivo",
    "suino_integrado": "Suíno integrado",
    "frango_congelado": "Frango congelado",
    "frango_resfriado": "Frango resfriado",
    "laranja_industria": "Laranja indústria",
    "laranja_in_natura": "Laranja in natura",
    "farelo_soja": "Farelo de soja",
    "diesel": "Diesel",
    "frango_vivo": "Frango vivo",
    "feijao_generico": "Feijão (tipo não informado)",
    "algodao_pluma": "Algodão em pluma",
    "algodao_caroco": "Algodão em caroço",
    "laranja_generica": "Laranja (destino não informado)",
    "ovos": "Ovos de galinha (unidade declarada pela fonte)",
    "amendoim": "Amendoim em casca",
    "cafe_beneficiado": "Café beneficiado pelo produtor (tipo não informado)",
    "cafe_coco": "Café em coco (kg/renda, unidade da fonte)",
    "aveia": "Aveia",
    "centeio": "Centeio",
    "batata_lisa": "Batata lisa",
    "beterraba": "Beterraba",
    "cebola": "Cebola",
    "cenoura": "Cenoura",
    "chuchu": "Chuchu",
    "couve_flor": "Couve-flor",
    "repolho": "Repolho",
    "tomate": "Tomate",
    "abacate": "Abacate",
    "banana_nanica": "Banana nanica/caturra",
    "erva_mate": "Erva-mate verde",
    "fumo_estufa": "Fumo estufa",
    "fumo_galpao": "Fumo galpão",
    "casulo_primeira": "Casulo de primeira",
    "ovo_grande": "Ovo grande (30 dúzias)",
    "ovo_medio": "Ovo médio (30 dúzias)",
    "vaca_em_pe": "Vaca em pé (unidade da fonte)",
    "suino_carcaca": "Carcaça suína especial",
    "tilapia": "Tilápia ao produtor",
    "mandioca_fecula": "Fécula de mandioca",
    "mandioca_farinha_fina": "Farinha de mandioca seca fina",
    "mandioca_farinha_grossa": "Farinha de mandioca seca grossa",
    "outro": "Outro produto (série local)"
}
CEPEA_PRODUCTS = frozenset(["boi","bezerro","leite","milho","soja","soja_parana","cafe","cafe_robusta","algodao","arroz","trigo","acucar","acucar_refinado","etanol_hidratado","etanol_anidro","suino","frango_congelado","frango_resfriado","laranja_industria","laranja_in_natura"])
UNITS = frozenset(["BRL/@","BRL/15kg","BRL/sc60kg","BRL/sc50kg","BRL/kg","BRL/t","BRL/ton","BRL/L","BRL/cabeca","BRL/cx40.8kg","cBRL/lb","BRL/tATR","BRL/kgATR","BRL/m3","USD/sc60kg","USD/t","USD/lb","USD/@","USD/sc50kg","cUSD/lb","USD/cabeca","USD/L","USD/kg","BRL/25kg","BRL/kg_renda","BRL/23kg","BRL/20kg","BRL/22kg","BRL/dz","BRL/28kg","BRL/30dz","BRL/50kg","BRL/un","BRL/40.8kg"])
FREQUENCIES = frozenset(("daily", "weekly", "monthly", "annual", "irregular"))
KINDS = frozenset(("producer", "physical_indicator", "wholesale", "retail", "local", "future_settlement"))
SOURCES = frozenset(("conab_siagro", "cepea", "ibge", "b3", "anp", "deral", "conab_painel", "local"))
D = Decimal


def _today():
    return datetime.now(timezone(timedelta(hours=-3))).date()


def _date(s):
    if not isinstance(s, str) or not re.fullmatch(r"\d{4}-\d{2}-\d{2}", s):
        raise ValueError("Use an ISO calendar date.")
    d = date.fromisoformat(s)
    if d.year < 1990:
        raise ValueError("Series dates must be in 1990 or later.")
    return d


def _label(s):
    if not isinstance(s, str) or not re.fullmatch(r"[A-Za-z0-9À-ÖØ-öø-ÿ][A-Za-z0-9À-ÖØ-öø-ÿ ._()/+%-]{0,79}", s):
        raise ValueError("Use a short market label, without personal data.")
    return s


def _arr(x,n=None):
    if not isinstance(x,list) or (n is not None and len(x)!=n):
        raise ValueError("Invalid market array.")
    return x


def _price(s):
    if not isinstance(s,str) or not re.fullmatch(r"[0-9]{1,9}(?:\.[0-9]{1,6})?",s):
        raise ValueError("Use positive decimal price strings, at most six decimal places.")
    v=D(s)
    if not 0<v<=D("100000000"):
        raise ValueError("Price outside supported range.")
    return v


def _reject(_):
    raise ValueError("Market files use only arrays and strings.")


@dataclass(frozen=True)
class MarketSummary:
    product: str
    market: str
    unit: str
    kind: str
    frequency: str
    source: str
    observations: int
    first_date: str
    latest_date: str
    latest: Decimal
    previous: Decimal | None
    change_pct: Decimal | None
    minimum: Decimal
    maximum: Decimal
    mean: Decimal
    age_days: int


def summarize_market(data, *, as_of=None):
    """Validate and summarize each independent series; missing data is absent.

    as_of is explicit for reproducible tests. Change compares the last two
    observed dates, not an assumed daily or weekly interval. No interpolation,
    unit conversion, source blending, inflation correction or future forecast.
    """
    cutoff=_today() if as_of is None else _date(as_of)
    tag,rows=_arr(data,2)
    if tag!=SCHEMA or not 1<=len(_arr(rows))<=MAX_SERIES:
        raise ValueError("Unsupported market schema or series count.")
    seen=set()
    total=0
    result=[]
    for row in rows:
        product,market,unit,kind,freq,source,points=_arr(row,7)
        if not all(isinstance(x,str) for x in (product,market,unit,kind,freq,source)):
            raise ValueError("Invalid market metadata.")
        _label(market)
        if product not in CATALOG or unit not in UNITS or kind not in KINDS or freq not in FREQUENCIES or source not in SOURCES:
            raise ValueError("Unknown product, unit, market type, frequency or source.")
        key=(product,market,unit,kind,freq,source)
        if key in seen:
            raise ValueError("Duplicate series identity; combine observations explicitly.")
        seen.add(key)
        total+=len(_arr(points))
        if not points or total>MAX_POINTS:
            raise ValueError("Use 1 to 30000 observations in total.")
        values=[]
        dates=set()
        for p in points:
            s,v=_arr(p,2)
            d=_date(s)
            if d>cutoff or d in dates:
                raise ValueError("Future or duplicate observation date.")
            dates.add(d)
            values.append((d,_price(v)))
        if source == "b3" or kind == "future_settlement":
            from .market_history import validate_b3_row
            validate_b3_row(product,market,unit,kind,freq,source,points)
        values.sort()
        prices=[v for _,v in values]
        last=prices[-1]
        prev=prices[-2] if len(prices)>1 else None
        with localcontext() as ctx:
            ctx.prec=40
            result.append(MarketSummary(*key,len(values),values[0][0].isoformat(),
                          values[-1][0].isoformat(),last,prev,
                          (last/prev-1)*100 if prev is not None else None,
                          min(prices),max(prices),sum(prices,D(0))/len(prices),
                          (cutoff-values[-1][0]).days))
    return tuple(result)


def parse_market_json(text, *, as_of=None):
    if not isinstance(text,str) or len(text)>MAX_BYTES:
        raise ValueError("Market file exceeds 2 MiB.")
    try:
        if len(text.encode("utf-8"))>MAX_BYTES:
            raise ValueError("Market file exceeds 2 MiB.")
        data=json.loads(text.removeprefix("\ufeff"),object_pairs_hook=_reject,
                        parse_int=_reject,parse_float=_reject,parse_constant=_reject)
        summarize_market(data,as_of=as_of)
        return data
    except (ValueError,TypeError,RecursionError,UnicodeError):
        raise ValueError("Invalid market JSON; verify source, unit, date, price and duplicates.") from None


def market_json(data, *, as_of=None):
    summarize_market(data,as_of=as_of)
    text=json.dumps(data,ensure_ascii=True,separators=(",",":"))+"\n"
    if len(text.encode("utf-8"))>MAX_BYTES:
        raise ValueError("Market file exceeds 2 MiB.")
    return text


def read_market(path, *, as_of=None):
    return parse_market_json(_local_text(path,MAX_BYTES),as_of=as_of)


def fetch_cepea_market(product, start, end, *, praca=None, noncommercial=False):
    """Explicit private, noncommercial download via optional installed agrobr.

    Confirm CEPEA terms before calling. Reject fallback sources, duplicate
    observations, unknown units, and rows outside the requested range.
    No automatic installation, background collection, upload or redistribution.
    agrobr may cache locally; consult its policies. This adapter does not
    independently verify timestamps or claim a current-day publication.
    """
    if noncommercial is not True:
        raise ValueError("Explicit noncommercial-use acknowledgement required.")
    if not isinstance(product,str) or product not in CEPEA_PRODUCTS:
        raise ValueError("Unsupported CEPEA product.")
    begin,finish=_date(start),_date(end)
    if not begin<=finish<=_today() or (finish-begin).days>3660:
        raise ValueError("Use an explicit past range of at most ten years.")
    if praca is not None:
        _label(praca)
    try:
        from agrobr.sync import cepea
    except ImportError:
        raise ValueError("Optional agrobr is unavailable; install it separately.") from None
    try:
        df=cepea.indicador(product,praca=praca,inicio=start,fim=end,
                            as_polars=False,return_meta=False,force_refresh=True)
        if not 1<=len(df)<=MAX_POINTS:
            raise ValueError("Unsupported row count.")
        groups={}
        for row in df.to_dict(orient="records"):
            src=getattr(row["fonte"],"value",row["fonte"])
            if src!="cepea":
                raise ValueError("Fallback source is not accepted.")
            rawdate=row["data"]
            if hasattr(rawdate,"date"):
                rawdate=rawdate.date()
            d=_date(str(rawdate))
            if not begin<=d<=finish:
                raise ValueError("Observation outside requested dates.")
            market=row["praca"]
            if market is None or str(market) in ("nan","<NA>","NaT",""):
                market="Praca nao informada"
            _label(market)
            unit=row["unidade"]
            value=D(str(row["valor"]))
            if not value.is_finite():
                raise ValueError("Missing or invalid observation.")
            text=format(value,"f")
            if "." in text:
                text=text.rstrip("0").rstrip(".")
            _price(text)
            groups.setdefault((market,unit),[]).append([d.isoformat(),text])
        freq="monthly" if product=="leite" else "weekly" if product.startswith("etanol_") else "daily"
        data=[SCHEMA,[[product,m,u,"physical_indicator",freq,"cepea",sorted(points)]
                      for (m,u),points in sorted(groups.items())]]
        market_json(data)
        return data
    except Exception:
        raise ValueError("CEPEA acquisition failed or returned incompatible/fallback data; no invented values.") from None
