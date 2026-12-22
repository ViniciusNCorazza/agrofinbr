"""Compare exact browser micro-BRL cashflows to Python Decimal reports."""
from decimal import Decimal as D, ROUND_HALF_UP, ROUND_CEILING
from pathlib import Path
import csv
import io
import json
import math
import subprocess
from check_production_history import GUIDED, embedded
from agrofinbr.economics import economic_budget
from agrofinbr.reconciliation import UNITS
from agrofinbr import analyze_project, activity_impacts, reconcile, exposure_csv

root=Path(__file__).resolve().parents[1]
p=subprocess.run(["node",str(root/"tests/test_browser_project.cjs")],cwd=root,
                 capture_output=True,text=True,check=True,timeout=30)
prefix="Project reference: "
data=json.loads(next(x[len(prefix):] for x in p.stdout.splitlines() if x.startswith(prefix)))
cases=[data]+json.loads(next(x[len("Project cases: "):] for x in p.stdout.splitlines() if x.startswith("Project cases: ")))
count=0
def equal(x,y):
    global count
    assert D(x)/1000000==y,(x,y)
    count+=1
fields=("receipts","operating_costs","taxes_withdrawals","capital_spending","debt_service","financing_inflows")
for data in cases:
    r=analyze_project(data["p"])
    for a,b in zip(data["r"],r.periods):
        assert a["start"]==b.start
        assert D(a["knownFuture"])/100==b.known_future_debt_service
        assert tuple(a["unknownFuture"])==b.unknown_future_debt_components
        for mode in ("base","stress"):
            x,y=a[mode],getattr(b,mode)
            for k,field in (("opening","opening_cash"),("reserve","minimum_reserve"),("before","cash_before_debt"),
                            ("closing","closing_cash"),("min","minimum_cash"),("reserveGap","maximum_reserve_shortfall")):
                equal(x[k],getattr(y,field))
            assert x["minMonth"]==y.minimum_cash_month
            equal(x["gap"],max(D(0),-y.minimum_cash))
            if y.coverage_ratio is None:
                assert x["coverage"] is None
            else:
                assert math.isclose(x["coverage"],float(y.coverage_ratio),rel_tol=1e-12)
            for v,k in zip(x["totals"],fields): equal(v,getattr(y,k))
            for m,n in zip(x["months"],y.rows):
                assert m["month"]==n.month
                equal(m["net"],n.net_cash_flow)
                equal(m["close"],n.closing_cash)
                for v,k in zip(m["amounts"],fields): equal(v,getattr(n,k))
print(f"Python/JavaScript project parity: {count} exact monetary fields agree across {len(cases)} projects.")

# Independent cash ledger. Rebuild every month from the original components,
# including the dates that move beyond month twelve, using Decimal only.

variants = json.loads(next(line.removeprefix("Activity scenarios: ")
                           for line in p.stdout.splitlines() if line.startswith("Activity scenarios: ")))
period = cases[0]["p"][1][0]
for variant in variants:
    code, price, volume, costs, delay = variant["settings"]
    receipts = [D(0)] * 24
    expenses = [D(0)] * 12
    revenue_factor, volume_factor, cost_factor = [
        1 + D(s.replace(",", ".")) / 100 for s in (price, volume, costs)
    ]
    for name, _, entries, _ in period[5]:
        for i, values in enumerate(entries):
            sale, cost, taxes, investment, debt, inflow = map(D, values)
            if name == code:
                sale = (sale * revenue_factor * volume_factor).quantize(D(".01"), ROUND_HALF_UP)
                cost = (cost * cost_factor).quantize(D(".01"), ROUND_HALF_UP)
            receipts[i + (int(delay) if name == code else 0)] += sale
            expenses[i] += cost + taxes + investment + debt - inflow
    balance = low = D(period[1])
    for i, month in enumerate(variant["trial"]["months"]):
        balance += receipts[i] - expenses[i]
        equal(month["close"], balance)
        low = min(low, balance)
    equal(variant["trial"]["reserveGap"], max(D(0), D(period[2]) - low))
    assert D(variant["tail"]) / 100 == sum(receipts[12:])
print(f"Activity schedules: {len(variants)} delays matched independent Decimal balances and deferred receipts.")

# The Python implementation uses cumulative losses while the browser reruns
# the monthly price-only scenario. Check every activity in all generated cases.
browser_impacts = json.loads(next(line.removeprefix("Activity impacts: ")
                                for line in p.stdout.splitlines() if line.startswith("Activity impacts: ")))
assert len(cases) == len(browser_impacts)
compared = 0
for case, periods in zip(cases, browser_impacts):
    expected = analyze_project(case["p"]).periods
    assert len(expected) == len(periods)
    for period, values in zip(expected, periods):
        impacts = activity_impacts(period)
        assert len(values) == len(impacts)
        for impact, value in zip(impacts, values):
            assert impact.code == value["code"]
            equal(value["net"], impact.operating_net)
            equal(value["without"], impact.reserve_gap_without)
            equal(value["relief"], impact.reserve_relief)
            threshold = None if value["drop"] is None else D(value["drop"]) / 100
            assert threshold == impact.maximum_receipts_drop_pct
            compared += 1
print(f"Reserve impact: {compared} activities agreed, including undefined drop thresholds.")

sale_units = json.loads(next(line.removeprefix("Reconciliation units: ")
                             for line in p.stdout.splitlines() if line.startswith("Reconciliation units: ")))
assert sorted(sale_units) == sorted(UNITS)
ledgers = json.loads(next(line.removeprefix("Reconciliations: ")
                          for line in p.stdout.splitlines() if line.startswith("Reconciliations: ")))
assert {line[4] for case in ledgers for line in case["plan"][3] if line[0] == "sale"} == set(UNITS)
for case in ledgers:
    browser = case["result"]
    ledger = reconcile(case["plan"])
    assert exposure_csv(ledger) == case["exposure"], case["plan"][3]
    assert tuple(D(v)/100 for v in browser["gains"]) == ledger.gains
    assert tuple(D(v)/100 for v in browser["losses"]) == ledger.losses
    for key, column in (("removed", ledger.removed_sales), ("internal", ledger.internal),
                        ("adjustments", ledger.adjustments), ("fixed", ledger.fixed), ("spot", ledger.spot)):
        assert tuple(D(v)/100 for v in browser[key]) == column
    for i, row in enumerate(ledger.reconciled.rows):
        assert tuple(D(v)/100 for v in browser["rows"][i]) == tuple(getattr(row, k) for k in fields)
        equal(browser["trial"]["months"][i]["close"], row.closing_cash)
        equal(browser["without"]["months"][i]["close"], ledger.without_futures.rows[i].closing_cash)
        assert row.closing_cash - ledger.without_futures.rows[i].closing_cash == sum(ledger.adjustments[:i+1])
    equal(browser["trial"]["reserveGap"], ledger.reconciled.maximum_reserve_shortfall)
    equal(browser["without"]["reserveGap"], ledger.without_futures.maximum_reserve_shortfall)
    equal(browser["without"]["closing"], ledger.without_futures.closing_cash)
print(f"Reconciliation: {len(ledgers)} scenarios across {len(UNITS)} units agreed for all 12 months and all cash columns.")

# Independent money ledger for the first-use workflow. Do not derive the
# expected balances from the exported project or from browser-calculated totals.


def rounded(value):
    return value.quantize(D(".01"), rounding=ROUND_HALF_UP)


def distribute(amount, n):
    base, extra = divmod(int(amount * 100), n)
    return [D(base + (index < extra)) / 100 for index in range(n)]


def check_funding(cash, reserve, balances):
    """Funding retained through each date must cover exactly the worst gap so far."""
    assert len(cash["funding"]) == len(balances) == 13
    retained = D(0)
    for i, cents in enumerate(cash["funding"]):
        assert isinstance(cents, str) and cents.isascii() and cents.isdigit()
        retained += D(cents) / 100
        required = max(D(0), D(reserve) - min(balances[:i+1]))
        assert retained == required, (i, retained, required)
    assert retained == D(cash["gap"]) / 100


def check_payment_windows(windows, reserve, balances, flows):
    """Replay a fixed monthly payment, then try one extra cent per instalment."""
    assert len(windows) == len(flows) == 12
    for count, choices in enumerate(windows, 1):
        assert len(choices) == 13 - count
        for first, choice in enumerate(choices):
            last = first + count - 1
            assert (choice["first"], choice["last"]) == (first, last)
            # balances[0] is the opening, before any payment can be made.
            prior = balances[:first+1]
            later = balances[first+1:]
            shortfall = max(D(0), reserve - min(later))
            assert D(choice["before"]) / 100 == max(D(0), reserve - min(prior))
            assert D(choice["shortfall"]) / 100 == shortfall
            cents = choice["limit"]
            assert isinstance(cents, str) and cents.isascii() and cents.isdigit()
            payment = D(cents) / 100
            if shortfall:
                assert payment == 0
                assert choice["binding"] == first + later.index(min(later))
                continue

            # Keep the paid money out of the ledger after the final instalment.
            balance = higher = prior[-1]
            breach = None
            for month in range(first, 12):
                balance += flows[month]
                higher += flows[month]
                if month <= last:
                    balance -= payment
                    higher -= payment + D("0.01")
                assert balance >= reserve, (choice, month, balance, reserve)
                if breach is None and higher < reserve:
                    breach = month
            assert breach is not None and breach == choice["binding"], (choice, breach)


def guided_oracle(plan, result, comparison, exported, windows):
    _, _, activities, drops, calendar, records = plan
    start, opening, reserve, dates, loan, investment, bond = calendar
    year, month = map(int, start.split("-"))
    months = [f"{year + (month+i)//12:04}-{(month+i)%12+1:02}" for i in range(-1, 11)]

    def per_month(amount, when):
        return distribute(amount, 12) if when == "all" else [amount if d == when else D(0) for d in months]

    assert exported.startswith("\ufeff") and exported.endswith("\r\n")
    rows = list(csv.DictReader(io.StringIO(exported.lstrip("\ufeff")), delimiter=";"))
    stressed = any(map(D, drops))
    assert len(rows) == len(activities) * (1 + stressed)
    assert len(comparison["rows"]) == len(activities)
    by_variant = {}
    losses = []

    def decimal(row, key):
        return D(row[key].replace(",", ".")) if row[key] else None

    for variant, (price_drop, volume_drop) in (("base", (0, 0)), ("stress", map(D, drops[:2]))):
        flows = [D(0)] * 12
        rise = D(drops[2]) if variant == "stress" and len(drops) == 3 else D(0)
        total_extra = D(0)
        by_variant[variant] = []
        for i, (code, size, productivity, price, cost, unit, *references) in enumerate(activities):
            qty = rounded(D(size)*D(productivity or 1))
            expense = rounded(D(cost) * (D(size) if unit == "unit" else 1))
            floor = (expense/qty).quantize(D(".01"), rounding=ROUND_CEILING)
            assert D(result["items"][i]["floor"])/100 == floor
            volume = rounded(qty * (100 - volume_drop) / 100)
            unit_price = rounded(D(price) * (100 - price_drop) / 100)
            sales = rounded(volume * unit_price)
            if rise and code in ("corte", "leite"):
                amount = D(references[2][0][int(code == "corte")])
                feed = rounded(amount * D(size)) if unit == "unit" else amount
                extra = rounded(feed * rise / 100)
                expense += extra
                total_extra += extra
            floor = (expense / volume).quantize(D(".01"), rounding=ROUND_CEILING) if volume else None
            if variant == "stress":
                simulated = result["items"][i]["scenario"]
                assert D(simulated["newCost"]) / 100 == expense
                assert (D(simulated["floor"]) / 100 if simulated["floor"] is not None else None) == floor
            margin = sales - expense
            rate = rounded(margin * 100 / sales) if sales else None
            per_scale = rounded(margin / D(size))
            budget = economic_budget(sales, expense, quantity=volume)
            assert budget.gross_margin == margin
            return_pct = rounded(margin * 100 / expense) if expense else None
            target = None if expense and not unit_price else D(0)
            if unit_price:
                target = (expense / unit_price).quantize(D(".01"), ROUND_CEILING)
            yield_target = None
            if code != "leite" and target is not None:
                # First representable productivity whose rounded volume covers target.
                lo, hi = 0, int(target * 100 / D(size)) + 1
                while lo < hi:
                    middle = (lo + hi) // 2
                    if rounded(D(middle) / 100 * D(size)) >= target:
                        hi = middle
                    else:
                        lo = middle + 1
                yield_target = D(lo) / 100
            item = comparison["rows"][i]
            assert code == item["code"] == dates[i][0]
            measures = item["base" if variant == "base" else "scenario"]
            for key, amount in (("returnPct", return_pct), ("volume", target), ("yieldNeeded", yield_target)):
                assert (D(measures[key]) / 100 if measures[key] is not None else None) == amount
            assert D(measures["margin"]) / 100 == margin
            assert D(measures["perScale"]) / 100 == per_scale
            assert (D(measures["rate"]) / 100 if measures["rate"] is not None else None) == rate
            if variant == "base" or stressed:
                row = rows[i * (1 + stressed) + (variant == "stress")]
                assert row["atividade"] == code
                assert row["cenario"] == ("previsto" if variant == "base" else "simulado")
                assert decimal(row, "alta_alimentacao_pct") == (rise if code in ("corte", "leite") else None)
                assert decimal(row, "margem_pct_gastos") == return_pct
                assert decimal(row, "volume_equilibrio") == target
                assert decimal(row, "produtividade_equilibrio") == yield_target
                keys = ("escala", "volume", "preco_brl", "vendas_brl", "gastos_brl", "margem_brl",
                        "margem_pct_vendas", "margem_brl_por_escala", "preco_minimo_brl")
                assert [decimal(row, k) for k in keys] == [
                    D(size), volume, unit_price, sales, expense, margin, rate, per_scale, floor]
            _, income, payment = dates[i]
            net = [a-b for a, b in zip(per_month(sales, income), per_month(expense, payment))]
            by_variant[variant].append(net)
            flows = [v+n for v, n in zip(flows, net)]
        if rise:
            assert D(result["feedExtra"]) / 100 == total_extra
        if loan:
            amount, release, total, first, count_text = loan
            flows[months.index(release)] += D(amount)
            for j, payment in enumerate(distribute(D(total), int(count_text))):
                flows[months.index(first)+j] -= payment
        if investment:
            flows[months.index(investment[1])] -= D(investment[0])
        if bond:
            value, lock, refund, back = bond
            flows[months.index(lock)] -= D(value)
            if back:
                flows[months.index(back)] += D(refund)
        balance = low = D(opening)
        balances = [balance]
        trough = -1
        for j, change in enumerate(flows):
            balance += change
            balances.append(balance)
            if balance < low:
                low, trough = balance, j
            assert D(result[variant]["balances"][j])/100 == balance
        assert D(result[variant]["gap"])/100 == max(0, D(reserve)-low)
        check_funding(result[variant], reserve, balances)
        check_payment_windows(windows[variant], D(reserve), balances, flows)
    assert comparison["trough"] == trough
    for i, row in enumerate(comparison["rows"]):
        delta = [a-b for a, b in zip(by_variant["base"][i], by_variant["stress"][i])]
        loss, impact = sum(delta), sum(delta[:trough+1])
        losses.append(loss)
        assert D(row["loss"]) / 100 == loss
        assert D(row["throughTrough"]) / 100 == impact
        if stressed:
            line = rows[2*i+1]
            assert decimal(line, "reducao_margem_brl") == loss
            assert decimal(line, "reducao_caixa_acumulada_brl") == impact
            assert line["menor_saldo_simulado_em"] == ("abertura" if trough < 0 else months[trough])
    assert comparison["leaders"] == [a[0] for a, loss in zip(activities, losses) if loss and loss == max(losses)]
    project = analyze_project(result["project"]).periods[0]
    for i, row in enumerate(project.base.rows):
        assert row.closing_cash == (D(result["base"]["balances"][i])+D(result["base"]["held"][i]))/100
    for record, summary in zip(records, result["tracking"]):
        _, stock, sold, events = record
        delivered = sum(D(e[1]) for e in events)
        due = sum(rounded(D(q)*D(price or 0))-D(paid) for _, q, price, paid, _ in events)
        assert [D(summary[k])/100 for k in ("stored", "free", "remaining", "due")] == [
            D(stock)-delivered, D(stock)-D(sold), D(sold)-delivered, due]


guided = json.loads(next(line.removeprefix("Guided cases: ")
                         for line in p.stdout.splitlines() if line.startswith("Guided cases: ")))
for case in guided:
    guided_oracle(case["data"], case["result"], case["comparison"], case["csv"], case["windows"])
print(f"Guided plan: {len(guided)} cases agreed with independent Decimal margins, CSV, cash, funding, collateral, inventory and receipts.")
print(f"Payment limits: {len(guided) * 2 * sum(range(1, 13))} start and duration combinations checked across both scenarios.")


def check_contracts(record, report):
    """Rebuild volumes and money by shipment, without using ledger rows."""
    code, _, sold, _, invoices, contracts = record
    remaining = {bill[0]: bill for bill in invoices if bill[1]}
    reserved = D(0)
    for contract, result in zip(contracts, report["contracts"], strict=True):
        number, unit, volume, price, links = contract
        assert unit == {"soja": "soja_sc60", "milho": "milho_sc60"}[code]
        assert result["id"] == number
        assert result["count"] == len(links) == len({delivery for _, delivery in links})
        reserved += D(volume)
        shipped = billed = paid = D(0)
        for key, delivery in links:
            _, _, quantity, rate, _, instalments = remaining.pop(key)
            assert D(rate) == D(price)
            shipped += D(quantity)
            billed += (D(quantity)*D(price)).quantize(D(".01"), rounding=ROUND_HALF_UP)
            paid += sum(D(value) for _, _, payments in instalments for _, value in payments)
            lines = [line for line in report["ledger"]["lines"] if line["id"] == key]
            assert len(lines) == len(instalments)
            assert all((line["contract"], line["delivery"]) == (number, delivery) for line in lines)
        assert 0 < shipped <= D(volume)
        keys = ("amount", "rate", "delivered", "remaining", "billed", "received", "due")
        assert [D(result[k])/100 for k in keys] == [
            D(volume), D(price), shipped, D(volume)-shipped, billed, paid, billed-paid]
    assert reserved + sum(D(bill[2]) for bill in remaining.values()) <= D(sold)


def check_invoices(data, result):
    """Reconstruct receipts and balances from the source documents in reais."""
    start = data[4][0]
    year, month = map(int, start.split("-"))
    dates = [f"{year+(month-1+i)//12:04d}-{(month-1+i)%12+1:02d}" for i in range(12)]
    cutoff = data[6]
    base = analyze_project(result["project"]).periods[0]
    revised = analyze_project(result["invoiceProject"]).periods[0]
    receipts = [row.receipts for row in base.base.rows]
    for record, report in zip(data[5], result["tracking"], strict=True):
        if len(record) == 4:
            continue
        code, stock, sold, _, invoices = record[:5]
        if len(record) == 6:
            check_contracts(record, report)
        old = next(c for c in base.components if c.code == code)
        new = next(c for c in revised.components if c.code == "faturas_" + code)
        actual = dict.fromkeys(dates, D(0))
        total = collected = late = expected = outside = volume = D(0)
        for _, delivered, qty, price, prior, parts in invoices:
            volume += D(qty or 0)
            face = D(prior) if prior else (D(qty)*D(price)).quantize(D(".01"), rounding=ROUND_HALF_UP)
            assert face == sum(D(p[1]) for p in parts)
            total += face
            for due, amount, payments in parts:
                balance = D(amount)
                for when, value in payments:
                    actual[when] += D(value)
                    collected += D(value)
                    balance -= D(value)
                assert balance >= 0
                if due <= cutoff:
                    late += balance
                elif due in dates:
                    expected += balance
                    actual[due] += balance
                else:
                    outside += balance
        assert total - collected == late + expected + outside
        assert [D(report["ledger"][k])/100 for k in ("due", "overdue", "future", "beyond")] == [
            total-collected, late, expected, outside]
        assert D(report["stored"])/100 == D(stock)-volume
        assert D(report["remaining"])/100 == D(sold)-volume
        for i, when in enumerate(dates):
            assert new.months[i].receipts == actual[when]
            receipts[i] += actual[when] - old.months[i].receipts
    minimum = balance = D(data[4][1])
    balances = [balance]
    bond = data[4][6]
    for i, row in enumerate(base.base.rows):
        balance += row.net_cash_flow - row.receipts + receipts[i]
        assert revised.base.rows[i].closing_cash == balance
        free = balance
        if bond and dates[i] >= bond[1]:
            free -= D(bond[0])
            if bond[3] and dates[i] >= bond[3]:
                free += D(bond[2])
        minimum = min(minimum, free)
        balances.append(free)
        assert free == D(result["invoiceCash"]["balances"][i])/100
    assert D(result["invoiceCash"]["gap"])/100 == max(0, D(data[4][2])-minimum)
    check_funding(result["invoiceCash"], data[4][2], balances)


invoice_cases = json.loads(next(line.removeprefix("Invoice cases: ")
                               for line in p.stdout.splitlines() if line.startswith("Invoice cases: ")))
for case in invoice_cases:
    check_invoices(case["data"], case["result"])
print(f"Receivables: {len(invoice_cases)} cases agreed with Decimal instalments and monthly cash.")


def yearly_oracle(case):
    """Recover outstanding principal from the original invoices, in reais."""
    source, current, result = (case[k] for k in ("source", "current", "result"))
    expected = {}
    for code, _, _, _, bills in source[5]:
        for number, _, _, _, _, parts in bills:
            for part, (due, face, receipts) in enumerate(parts, 1):
                net = D(face) - sum(D(v) for _, v in receipts)
                if net:
                    expected[source[4][0], code, number, str(part)] = (due, net)
    closed, lines = current[7]
    assert closed == source[6]
    assert len(expected) == len(lines)
    history = result["tracking"][-1]["ledger"]
    assert D(history["opening"])/100 == sum(net for _, net in expected.values())
    year, month = map(int, current[4][0].split("-"))
    dates = [f"{year+(month-1+i)//12:04d}-{(month-1+i)%12+1:02d}" for i in range(12)]
    flows = dict.fromkeys(dates, D(0))
    late = later = outside = D(0)
    for start, code, number, part, due, face, payments in lines:
        assert expected.pop((start, code, number, part)) == (due, D(face))
        balance = D(face)
        for date, amount in payments:
            flows[date] += D(amount)
            balance -= D(amount)
        if due <= current[6]:
            late += balance
        elif due in flows:
            flows[due] += balance
            later += balance
        else:
            outside += balance
    assert not expected
    assert [D(history[k])/100 for k in ("overdue", "future", "beyond")] == [late, later, outside]
    # New crop and carried payments are independent, including when both
    # seasons use the same invoice number. All figures here are synthetic.
    assert D(result["sales"])/100 == D("50000")
    if current[5]:
        flows["2027-07"] += D("29999.99")
        if current[6] < "2027-08":
            flows["2027-08"] += D("22000.01")
    else:
        flows["2028-02"] += D("50000")
    period = analyze_project(result["invoiceProject"]).periods[0]
    balance = minimum = D(current[4][1])
    balances = [balance]
    for i, row in enumerate(period.base.rows):
        assert flows[dates[i]] == row.receipts
        balance += flows[dates[i]] - (D("10000") if dates[i] == "2027-12" else 0)
        minimum = min(minimum, balance)
        balances.append(balance)
        assert row.closing_cash == balance == D(result["invoiceCash"]["balances"][i])/100
    assert D(result["invoiceCash"]["gap"])/100 == max(0, D(current[4][2])-minimum)
    check_funding(result["invoiceCash"], current[4][2], balances)


yearly_cases = json.loads(next(line.removeprefix("Yearly cases: ")
                              for line in p.stdout.splitlines() if line.startswith("Yearly cases: ")))
for case in yearly_cases:
    yearly_oracle(case)
print(f"Annual rollover: {len(yearly_cases)} closures and {12*len(yearly_cases)} monthly balances agreed.")


contract_cases = json.loads(next(line.removeprefix("Contract cases: ")
                                 for line in p.stdout.splitlines() if line.startswith("Contract cases: ")))
assert len(contract_cases) == 12
for case in contract_cases:
    check_invoices(case["data"], case["result"])
print(f"Physical contracts: {len(contract_cases)} cases and {12*len(contract_cases)} monthly balances agreed.")


def check_delivery_carry(source, data, result):
    """Reconstruct the physical opening and all receipts from both years."""
    start = source[4][0]
    code, _, _, _, old_bills, contracts = source[5][0]
    number, unit, volume, price, links = contracts[0]
    invoices = {bill[0]: bill for bill in old_bills}
    pending = D(volume) - sum(D(invoices[key][2]) for key, _ in links)
    origin, product, measure, contract, qty, rate, used, shipments = data[7][2][0]
    assert (origin, product, measure, contract, rate) == (start, code, unit, number, price)
    assert D(qty) == pending and set(used) == {key for _, key in links}
    expected = {}
    for bill, _, _, _, _, parts in old_bills:
        for i, (due, face, payments) in enumerate(parts, 1):
            unpaid = D(face)-sum(D(v) for _, v in payments)
            if unpaid:
                expected[bill, str(i)] = due, unpaid

    year, month = map(int, data[4][0].split("-"))
    dates = [f"{year+(month-1+i)//12:04d}-{(month-1+i)%12+1:02d}" for i in range(12)]
    flows = dict.fromkeys(dates, D(0))

    def receive(due, face, payments):
        balance = D(face)
        for when, amount in payments:
            flows[when] += D(amount)
            balance -= D(amount)
        if due > data[6] and due in flows:
            flows[due] += balance
        return balance

    for period, item, bill, part, due, face, payments in data[7][1]:
        assert (period, item) == (start, code)
        assert expected.pop((bill, part)) == (due, D(face))
        receive(due, face, payments)
    assert not expected
    shipped = billed = outstanding = D(0)
    for delivery, (_, _, quantity, fixed, _, parts) in shipments:
        assert delivery not in used and fixed == price
        shipped += D(quantity)
        amount = (D(quantity)*D(price)).quantize(D(".01"), rounding=ROUND_HALF_UP)
        assert amount == sum(D(face) for _, face, _ in parts)
        billed += amount
        outstanding += sum(receive(*part) for part in parts)
    physical = next(row for row in result["tracking"] if row.get("deferred"))
    assert D(physical["remaining"])/100 == pending-shipped
    assert D(physical["ledger"]["billed"])/100 == billed
    assert D(physical["due"])/100 == outstanding
    # Separate current crop. No old stock, nominal contract value or forecast
    # from the source year contributes to production or operating margin.
    assert (D(result["sales"])-D(result["cost"]))/100 == D("40000")
    flows["2028-02"] += D("50000")
    balance = D(data[4][1])
    balances = [balance]
    period = analyze_project(result["invoiceProject"]).periods[0]
    for i, row in enumerate(period.base.rows):
        assert row.receipts == flows[dates[i]]
        balance += flows[dates[i]] - (D("10000") if dates[i] == "2027-12" else 0)
        balances.append(balance)
        assert row.closing_cash == balance == D(result["invoiceCash"]["balances"][i])/100
    check_funding(result["invoiceCash"], data[4][2], balances)


physical_cases = json.loads(next(line.removeprefix("Carried deliveries: ")
                                 for line in p.stdout.splitlines() if line.startswith("Carried deliveries: ")))
assert len(physical_cases) == 12
for case in physical_cases:
    check_delivery_carry(**case)
print(f"Carried deliveries: {len(physical_cases)} cases and {12*len(physical_cases)} monthly balances agreed.")


def check_prior_stock(data, stock, balances, reference):
    """Recompute in physical units, without using browser contract totals."""
    declared = {code: (unit, D(opening), D(loss)) for code, unit, opening, loss in data[8]}
    contracts = data[7][2]
    assert len(stock) == len({row[1] for row in contracts})
    for item in stock:
        code = item["code"]
        group = [row for row in contracts if row[1] == code]
        assert item["contracts"] == len(group)
        assert all(row[2] == item["unit"] for row in group)
        initial = sum(D(row[4]) for row in group)
        shipped = sum(D(bill[2]) for row in group for _, bill in row[7])
        assert [D(item[key])/100 for key in ("committed", "delivered", "remaining")] == [
            initial, shipped, initial-shipped]
        keys = ("opening", "loss", "available", "shortage", "excess")
        if code not in declared:
            assert all(item[key] is None for key in keys)
            continue
        unit, opening, loss = declared[code]
        assert unit == item["unit"]
        # Compare net opening against the original obligation. A delivery
        # consumes inventory and reduces outstanding volume by the same amount.
        net = opening-loss
        assert [D(item[key])/100 for key in keys] == [
            opening, loss, net-shipped, max(0, initial-net), max(0, net-initial)]
    assert balances == reference["result"]["invoiceCash"]["balances"]


stock_cases = json.loads(next(line.removeprefix("Stock cases: ")
                              for line in p.stdout.splitlines() if line.startswith("Stock cases: ")))
for case, reference in zip(stock_cases, physical_cases, strict=True):
    check_prior_stock(**case, reference=reference)
print(f"Prior stock: {len(stock_cases)} cases, {sum(len(c['stock']) for c in stock_cases)} product checks agreed.")


def check_months(data, history, stock=None):
    """Rebuild cumulative shipments from invoice quantities, ignoring instalments."""
    code, _, opening, losses = data[8][0]
    contracts = [c for c in data[7][2] if c[1] == code]
    committed = sum(D(c[4]) for c in contracts)
    bills = [bill for c in contracts for _, bill in c[7]]
    changes = [(m, D(q)) for c in contracts if len(c) == 9 for m, q in c[8]]
    elapsed = [row for row in losses if row[0] <= data[6]]
    for (date, lost, measured, *uses), row in zip(elapsed, history, strict=True):
        for key, value in zip(("consumed", "moved"), uses or ("", ""), strict=True):
            if value:
                assert D(row[key])/100 == D(value)
            else:
                assert row[key] is None
        shipped = sum(D(b[2]) for b in bills if b[1] == date)
        delivered = sum(D(b[2]) for b in bills if b[1] <= date)
        out = sum(D(v) for x in elapsed if x[0] <= date for v in [x[1], *x[3:]] if v)
        available = D(opening) - delivered - out
        expected = committed - delivered - sum(q for m, q in changes if m <= date)
        assert D(row["cancelled"])/100 == sum(q for m, q in changes if m == date)
        assert row["date"] == date
        assert [D(row[k])/100 for k in ("shipped", "lost", "balance", "remaining")] == [
            shipped, D(lost), available, expected]
        fields = ("measured", "variance", "uncovered")
        if measured == "":
            assert all(row[k] is None for k in fields)
        else:
            actual = D(measured)
            assert [D(row[k])/100 for k in fields] == [
                actual, actual-available, max(0, expected-actual)]

    if stock is not None:
        for j in (3, 4):
            known = [D(x[j]) for x in elapsed if len(x) > j and x[j]]
            if known:
                assert D(stock[j-3])/100 == sum(known)
            else:
                assert stock[j-3] is None
        assert [D(v)/100 for v in stock[2:]] == [
            available, max(0, expected-available), max(0, available-expected)]


monthly_cases = json.loads(next(line.removeprefix("Monthly stock: ")
                               for line in p.stdout.splitlines() if line.startswith("Monthly stock: ")))
assert len(monthly_cases) == 12
for case in monthly_cases:
    check_months(**case)
print(f"Monthly stock: {sum(len(c['history']) for c in monthly_cases)} month-end checks agreed.")

uses = json.loads(next(line.removeprefix("Other uses: ")
                       for line in p.stdout.splitlines() if line.startswith("Other uses: ")))
assert len(uses) == 12
for case in uses:
    check_months(**case)
print(f"Other stock uses: {sum(len(c['history']) for c in uses)} month-end checks agreed.")

changes = json.loads(next(line.removeprefix("Cancellations: ")
                          for line in p.stdout.splitlines() if line.startswith("Cancellations: ")))
assert len(changes) == 12
for case in changes:
    check_months(**case)
print(f"Contract cancellations: {sum(len(c['history']) for c in changes)} month-end checks agreed.")

# Rebuild all PAM observations from harvested hectares and tonnes in the
# dashboard. Only the original 16 crops sell in bags or tonnes.
production = embedded("painel", "PRODUCTION")
# PAM is the two-vector source. Include each crop with positive national
# hectares and tonnes in 2025, apart from the coffee total across species.
active = {product for product, places in production.items()
          if product != "2723" and len(places["1"]) == 2
          and all(type(row[-1]) is int and row[-1] > 0 for row in places["1"])}
assert set(GUIDED.values()) == active and len(GUIDED) == len(active)
kg_per_unit = {
    "arroz": 50, "mandioca": 1000, "cana": 1000, "laranja": 1000,
    **dict.fromkeys(("soja", "milho", "cafe", "canephora", "trigo", "feijao",
                     "sorgo", "aveia", "cevada", "canola", "girassol", "mamona"), 60),
}
history, pam = {}, {}
for code, product in GUIDED.items():
    assert len(production[product]) == 28
    for place, (areas, tonnes) in production[product].items():
        values = []
        for area, tons in zip(areas, tonnes, strict=True):
            value = None
            if type(area) is int and area > 0 and type(tons) is int and tons > 0:
                value = rounded(D(tons) * 1000 / (D(area) * kg_per_unit.get(code, 1)))
            values.append(value)
        history[code, place] = [None if v is None else str(v) for v in values]
        pam[code, place] = [[str(y), None if v is None else int(v * 100)]
                            for y, v in zip(range(2016, 2026), values[-10:], strict=True)]

# Reference yields are real. The area, price, costs and calendar are synthetic.
plans = []
codes = list(GUIDED)
for start in range(0, len(codes), 10):
    crops = codes[start:start+10]
    activities = [[code, "2.75", history[code, "1"][-1], "3.15", "923.57", "unit", ["1", "2025"]]
                  for code in crops]
    dates = [[code, f"2027-{i+1:02}", "2026-11"] for i, code in enumerate(crops)]
    plans.append(["agrofinbr-guide-v1", "demo", activities, ["8.50", "6.25"],
                  ["2026-11", "7500.00", "1000.00", dates, [], [], []], []])

# Synthetic package prices, net weights and volumes. Include a half-cent
# conversion, no volume, and small quantities where the two sales can agree
# despite rounding the unit price.
packages = []
for code in codes:
    kg = kg_per_unit.get(code, 1)
    for price, weight, qty in [("5.73", str(kg), "103.50"), ("0.01", str(kg*2), "3.00"),
                               ("32.59", "23.70", ""), ("45.00", "22.00", "17850.00"),
                               ("20.00", "40.80", "337.50"), ("10.00", "3.00", "0.01")]:
        packages.append([code, price, weight, qty])

# Batch the cutoffs in one Node process. At each distinct observation test
# equality in the base case and one hundredth above it in the scenario.
queries = [[code, place, len(history[code, place]), sorted({0} | {v for _, v in years if v is not None})]
           for (code, place), years in pam.items()]
coverage_script = r"""
const fs = require("node:fs"), vm = require("node:vm");
const page = fs.readFileSync("docs/projeto.html", "utf8"), ctx = {module: {exports: {}}};
vm.runInNewContext(page.match(/<script>([\s\S]*?)<\/script>/)[1], ctx);
const {regionalYield,yieldCoverage,guidePlan,paymentOptions,marginComparison,marginsCsv,yieldCsv} = ctx.module.exports;
const [queries,plans,packages] = JSON.parse(fs.readFileSync(0, "utf8"));
const quotes = packages.map(args => ctx.module.exports.packageQuote(...args));
const rows = queries.map(([code, place, length, targets]) => {
    const series = Array.from({length}, (_, i) => regionalYield(code, place, String(2026 - length + i)));
    const first = yieldCoverage(code, place, 0n);
    const impossible = yieldCoverage(code, place, 0n, null);
    const counts = targets.map(target => {
        const r = yieldCoverage(code, place, BigInt(target), BigInt(target) + 1n);
        return [r.count, r.base, r.scenario];
    });
    return [first, impossible.scenario, counts, series];
});
const runs = plans.map(plan => {
    const result = guidePlan(plan), windows = {base:[],stress:[]};
    for(let count=1;count<=12;count++){
        const [base,stress] = paymentOptions(result,plan,count);
        windows.base.push(base.windows);
        windows.stress.push(stress.windows);
    }
    const yields = plan[2].map(([code]) => yieldCsv(plan,code,"1"));
    return [result,marginComparison(result),marginsCsv(plan),windows,yields];
});
console.log(JSON.stringify([rows,runs,quotes], (_, v) => typeof v === "bigint" ? String(v) : v));
"""
checks, runs, quotes = json.loads(subprocess.check_output(
    ["node", "-e", coverage_script], cwd=root, input=json.dumps([queries, plans, packages]), text=True, timeout=30))
for (code, price, weight, qty), result in zip(packages, quotes, strict=True):
    kg = kg_per_unit.get(code, 1)
    exact = D(price) * kg / D(weight)
    rate = rounded(exact)
    assert D(result["price"]) / 100 == rate and result["rounded"] is (rate != exact), code
    if qty:
        direct = rounded(D(qty) * kg * D(price) / D(weight))
        assert D(result["quoted"]) / 100 == direct, code
        assert D(result["planned"]) / 100 == rounded(D(qty) * rate), code
    else:
        assert result["quoted"] is result["planned"] is None, code
print(f"Package conversions: {len(packages)} cases across {len(codes)} crops agreed with Decimal.")

observations = 0
for (code, place, length, targets), (first, impossible, counts, series) in zip(queries, checks, strict=True):
    assert series == history[code, place], (code, place)
    years = pam[code, place]
    values = [v for _, v in years if v is not None]
    observations += len(values)
    assert first["years"] == [[y, None if v is None else str(v)] for y, v in years], (code, place)
    assert first["count"] == first["base"] == len(values), (code, place)
    assert first["scenario"] is None and impossible is None, (code, place)
    for target, result in zip(targets, counts, strict=True):
        expected = [len(values), sum(v >= target for v in values), sum(v > target for v in values)]
        assert result == expected, (code, place, target, result, expected)
print(f"PAM yield coverage: {len(pam)} series, {observations} observations and "
      f"{10 * len(pam) - observations} gaps checked at each distinct threshold.")
positive = sum(v is not None for series in history.values() for v in series)
print(f"PAM complete history: {positive} positive yields and {sum(map(len, history.values()))-positive} gaps.")

for plan, (result, comparison, exported, windows, yields) in zip(plans, runs, strict=True):
    guided_oracle(plan, result, comparison, exported, windows)
    rows = list(csv.DictReader(io.StringIO(exported.lstrip("\ufeff")), delimiter=";"))
    for i, (activity, report) in enumerate(zip(plan[2], yields, strict=True)):
        code = activity[0]
        suffix = {1: "kg", 50: "sc50", 60: "sc60", 1000: "t"}[kg_per_unit.get(code, 1)]
        unit = ("arabica" if code == "cafe" else code) + "_" + suffix
        for row in rows[2*i:2*i+2]:
            assert (row["unidade_venda"], row["pam_local"], row["pam_ano"]) == (unit, "1", "2025")
            assert not row["conab_fonte"]
        annual = csv.DictReader(io.StringIO(report.lstrip("\ufeff")), delimiter=";")
        for row, (year, value) in zip(annual, pam[code, "1"], strict=True):
            assert (row["atividade"], row["ano"], row["unidade_por_ha"]) == (code, year, unit)
            assert row["rendimento"] == ("" if value is None else f"{D(value)/100:.2f}".replace(".", ","))
print(f"PAM guided plans: both scenarios, cash, units and CSV agreed for {len(codes)} crops.")

# Rebuild IBGE PPM yields from raw state series using Decimal.
milk = production["2682"]
cattle = embedded("projeto", "DAIRY")
derived = json.loads(next(x.removeprefix("PPM values: ") for x in p.stdout.splitlines()
                          if x.startswith("PPM values: ")))
assert set(derived) == set(milk) == set(cattle)
for place, records in derived.items():
    cows = cattle[place][1].split(",")
    expected = [(str(year), rounded(D(a) * 1000 / D(b)))
                for year, (a, b) in enumerate(zip(milk[place][0], cows, strict=True), 1974)
                if b and int(b) > 0 and type(a) is int]
    assert [(v["year"], D(v["liters"])) for v in records] == expected
print("PPM state and country productivity:", sum(map(len, derived.values())), "observations verified.")
