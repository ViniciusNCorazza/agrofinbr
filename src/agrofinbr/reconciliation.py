"""Rebuild a dated, independent farm cash scenario from original activity rows."""
from dataclasses import dataclass
from decimal import Decimal as D, ROUND_HALF_UP, localcontext
import csv
from io import StringIO
import json

from .budget_io import FIELDS, budget_csv
from .cashflow import CashMonth, LiquidityReport, cash_liquidity
from .hedge import CONTRACT_UNITS
from .project import (_arr, _code, _money, _pattern, _period, _reject,
                      MAX_PROJECT_BYTES, analyze_project)

SCHEMA = "agrofinbr-reconciliation-v1"
# Physical sale identifiers travel unchanged in V1 worksheets. Prices and
# volumes already use the same selling unit. No implicit conversion is needed.
UNITS = (
    "milho_sc60", "boi_arroba", "soja_sc60", "arabica_sc60", "canephora_sc60", "leite_l", "kg",
    "arroz_sc50", "aveia_sc60", "canola_sc60", "cevada_sc60", "feijao_sc60", "girassol_sc60",
    "mamona_sc60", "sorgo_sc60", "trigo_sc60", "cana_t", "laranja_t", "mandioca_t",
    "abacate_kg", "abobora_kg", "acai_kg", "acerola_kg", "alface_kg", "algodao_caroco_kg",
    "alho_kg", "amendoim_kg", "azeitona_kg", "banana_kg", "batata_doce_kg", "batata_inglesa_kg",
    "borracha_kg", "cacau_kg", "caqui_kg", "castanha_caju_kg", "cebola_kg", "cenoura_kg",
    "chuchu_kg", "cupuacu_kg", "dende_kg", "erva_mate_kg", "fava_kg", "figo_kg", "fumo_kg",
    "gergelim_kg", "goiaba_kg", "graviola_kg", "guarana_kg", "inhame_kg", "limao_kg", "maca_kg",
    "malva_kg", "mamao_kg", "manga_kg", "maracuja_kg", "melancia_kg", "melao_kg",
    "milho_verde_kg", "morango_kg", "noz_kg",
    "palmito_kg", "pera_kg", "pessego_kg", "pimenta_reino_kg", "pimentao_kg", "repolho_kg",
    "sisal_kg", "tangerina_kg", "tomate_kg", "triticale_kg", "urucum_kg", "uva_kg",
)
FUTURES = {"milho_sc60": "CCM", "boi_arroba": "BGI"}


@dataclass(frozen=True)
class ExposureEvent:
    """One receipt or futures cash movement. Only physical receipts carry volume.

    For a free-price receipt, covered and uncovered partition its volume.
    The settlement month is the assumed cash date, not an exchange expiry.
    """
    month: str
    kind: str
    activity: str
    lot: str
    unit: str
    amount: D
    volume: D | None = None
    covered: D | None = None
    uncovered: D | None = None
    contract: str | None = None
    contracts: int | None = None
    receipt: str | None = None
    settlement: str | None = None


@dataclass(frozen=True)
class Reconciliation:
    """Summary with an optional lot calendar.

    The original ten arguments construct a summary. Empty gross series mean
    that exposure is unavailable. Use reconcile() to compute all twelve
    months, including explicit zeros for months without futures.
    """
    start: str
    original: LiquidityReport
    reconciled: LiquidityReport
    without_futures: LiquidityReport
    entries: tuple
    fixed: tuple[D, ...]
    spot: tuple[D, ...]
    adjustments: tuple[D, ...]
    internal: tuple[D, ...]
    removed_sales: tuple[D, ...]
    events: tuple[ExposureEvent, ...] = ()
    gains: tuple[D, ...] = ()
    losses: tuple[D, ...] = ()


def _positive(value):
    amount = _money(value)
    if not amount:
        raise ValueError("Expected a positive amount.")
    return amount


def _index(value):
    year, month = _period(value).split("-")
    return int(year)*12 + int(month)


def reconcile(data):
    """Reprice whole monthly receipts, or cancel matching internal cash flows.

    Compute against immutable source balances. A new receipt or a loss on a
    future can never fund the removal of another entry in the same pass.
    """
    tag, project, start, entries = _arr(data, 4)
    if tag != SCHEMA or not 1 <= len(_arr(entries)) <= 192:
        raise ValueError("Expected 1 to 192 reconciliation entries.")
    offset = _index(start)
    period = next((r for r in analyze_project(project).periods if r.start == start), None)
    if period is None:
        raise ValueError("Unknown project period.")
    activities = {p.code: p.months for p in period.components if p.scope == "activity"}

    def index(month):
        i = _index(month) - offset
        if not 0 <= i < 12:
            raise ValueError("Date outside selected period.")
        return i

    def activity(code, i):
        if _code(code) not in activities:
            raise ValueError("Select an operating activity.")
        return activities[code][i]

    def payment(qty, price, date, column):
        if qty:
            amount = (qty * _positive(price)).quantize(D("0.01"), rounding=ROUND_HALF_UP)
            column[index(date)] += amount
            return amount
        elif price != "" or date != "":
            raise ValueError("Unused price and date must be empty.")

    def post(i, event):
        amount = event.amount
        events.append(event)
        adjustments[i] += amount
        gains[i] += max(amount, D(0))
        losses[i] += max(-amount, D(0))

    fixed, spot, adjustments, internal, removed, gains, losses = (
        [D("0.00")]*12 for _ in range(7))
    sources, lots, settlements = set(), set(), set()
    events = []
    buyers = {}
    with localcontext() as ctx:
        ctx.prec = 40
        for line in entries:
            if not _arr(line) or line[0] not in ("sale", "internal"):
                raise ValueError("Unknown reconciliation entry.")
            kind, code, month, *terms = _arr(line, 5 if line[0] == "internal" else 12)
            i = index(month)
            source = activity(code, i).receipts
            if not source or (code, i) in sources:
                raise ValueError("Missing or already used monthly receipt.")
            sources.add((code, i))
            if kind == "internal":
                buyer, value = terms
                amount = _positive(value)
                costs = activity(buyer, i).operating_costs
                buyers[buyer, i] = buyers.get((buyer, i), D(0)) + amount
                if buyer == code or amount > source or buyers[buyer, i] > costs:
                    raise ValueError("Internal amount requires a distinct, matching expense.")
                internal[i] += amount
                continue
            lot, unit, qty, committed, price, date, market, receipt, future = terms
            if _code(lot) in lots or unit not in UNITS:
                raise ValueError("Duplicate lot or invalid unit.")
            lots.add(lot)
            total, booked = _positive(qty), _money(committed)
            if booked > total:
                raise ValueError("Committed volume exceeds physical volume.")
            free = total - booked
            removed[i] += source
            fixed_amount = payment(booked, price, date, fixed)
            free_amount = payment(free, market, receipt, spot)
            if booked:
                events.append(ExposureEvent(date, "fixado", code, lot, unit, fixed_amount, volume=booked))
            covered = D("0.00")
            contract = settlement = None
            if _arr(future):
                count, entry, exit_price, fee, settlement, prior = _arr(future, 6)
                j = index(settlement)
                contract = FUTURES.get(unit)
                if not contract or (contract, j) in settlements:
                    raise ValueError("Unsupported or repeated futures settlement.")
                settlements.add((contract, j))
                n = int(_pattern(count, r"[1-9][0-9]{0,8}"))
                covered = D(n * CONTRACT_UNITS[contract])
                if covered > free:
                    raise ValueError("Futures exceed unpriced physical volume.")
                net = covered * (_positive(entry) - _positive(exit_price)) - n * _money(fee)
                # Advances affect liquidity when they occur, not total P&L.
                previous = -1
                for item in _arr(prior):
                    when, value = _arr(item, 2)
                    k = index(when)
                    _pattern(value, r"-?[0-9]{1,13}\.[0-9]{2}")
                    if not previous < k < j or not 0 < D(value).copy_abs() <= D("1e12"):
                        raise ValueError("Require ordered nonzero adjustments before settlement.")
                    previous = k
                    post(k, ExposureEvent(when, "ajuste", code, lot, unit, D(value),
                                          contract=contract, receipt=receipt))
                    net -= D(value)
                post(j, ExposureEvent(settlement, "liquidacao", code, lot, unit, net,
                                      contract=contract, contracts=n, receipt=receipt))
            if free:
                events.append(ExposureEvent(receipt, "livre", code, lot, unit, free_amount, volume=free,
                                            covered=covered, uncovered=free-covered,
                                            contract=contract, settlement=settlement))
        rows, physical = [], []
        for i, m in enumerate(period.base.rows):
            values = [getattr(m, field) for field in FIELDS]
            values[0] += fixed[i] + spot[i] + gains[i] - removed[i] - internal[i]
            values[1] += losses[i] - internal[i]
            rows.append(CashMonth(*values))
            physical.append(CashMonth(values[0]-gains[i], values[1]-losses[i], *values[2:]))
        budget_csv(rows)
        result = cash_liquidity(rows, period.base.opening_cash, period.base.minimum_reserve)
        unhedged = cash_liquidity(physical, period.base.opening_cash, period.base.minimum_reserve)
        events.sort(key=lambda e: (e.month, e.lot, e.kind))
        return Reconciliation(start, period.base, result, unhedged, tuple(entries), tuple(fixed),
                              tuple(spot), tuple(adjustments), tuple(internal), tuple(removed),
                              tuple(events), tuple(gains), tuple(losses))


def exposure_csv(scenario: Reconciliation) -> str:
    """Export physical and derivative events with twelve reconciled closings.

    This audit trail is distinct from the cash budget accepted by Liquidity.
    """
    if (len(scenario.gains) != 12 or len(scenario.losses) != 12
            or (not scenario.events and any(scenario.removed_sales))):
        raise ValueError("Missing exposure calendar. Recalculate the worksheet with reconcile().")
    output = StringIO(newline="")
    output.write("\ufeff")
    writer = csv.writer(output, delimiter=";", lineterminator="\r\n")
    writer.writerow(("mes", "evento", "atividade", "lote", "unidade", "volume_fisico",
                     "com_futuro", "sem_futuro", "contrato", "contratos_liquidados",
                     "mes_recebimento_livre", "mes_liquidacao", "valor_brl",
                     "saldo_sem_futuros_brl", "saldo_com_futuros_brl", "falta_reserva_brl"))

    def decimal(value):
        if value is None:
            return None
        return format(value or D(0), ".2f").replace(".", ",")

    offset = _index(scenario.start) - 1
    events = iter(scenario.events)
    event = next(events, None)
    for i, (physical, hedged) in enumerate(zip(scenario.without_futures.rows,
                                               scenario.reconciled.rows, strict=True)):
        year, month = divmod(offset+i, 12)
        date = f"{year:04d}-{month+1:02d}"
        while event and event.month == date:
            writer.writerow((event.month, event.kind, event.activity, event.lot, event.unit,
                             decimal(event.volume), decimal(event.covered), decimal(event.uncovered),
                             event.contract, event.contracts, event.receipt, event.settlement,
                             decimal(event.amount), None, None, None))
            event = next(events, None)
        writer.writerow((date, "fechamento", *([None]*11), decimal(physical.closing_cash),
                         decimal(hedged.closing_cash), decimal(hedged.reserve_shortfall)))
    if event:
        raise ValueError("Event outside worksheet or out of order.")
    return output.getvalue()


def parse_reconciliation(text):
    """Read a bounded local worksheet. Recalculate all values, including hedge P&L."""
    if not isinstance(text, str) or len(text) > MAX_PROJECT_BYTES or len(text.encode()) > MAX_PROJECT_BYTES:
        raise ValueError("Reconciliation exceeds 256 KiB.")
    try:
        data = json.loads(text.removeprefix("\ufeff"), object_pairs_hook=_reject,
                          parse_int=_reject, parse_float=_reject, parse_constant=_reject)
    except (ValueError, RecursionError):
        raise ValueError("Invalid reconciliation JSON.") from None
    return reconcile(data)
