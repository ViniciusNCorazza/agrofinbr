"""Compare the dashboard's BCB windows and exports with the offline Python API."""
from datetime import date
from decimal import Decimal, ROUND_HALF_UP
import json
from pathlib import Path
import re
import subprocess

from agrofinbr.credit import credit_csv, read_credit_window
from check_production_history import embedded

ROOT = Path(__file__).resolve().parents[1]
BROWSER = r"""
const fs=require('node:fs'),vm=require('node:vm'),ctx={module:{exports:{}},TextEncoder};
const html=fs.readFileSync('docs/painel.html','utf8');
vm.runInNewContext(html.match(/<script>([\s\S]*?)<\/script>/)[1],ctx);
const {creditCsv,creditWindows}=ctx.module.exports;
const out={common:vm.runInNewContext('creditCsv(CREDIT)',ctx),
           full:vm.runInNewContext('creditCsv(creditHistory)',ctx)};
for(const mode of ['rolling','01','07','stock'])
 out[mode]=creditWindows(mode).map(w=>({...w,csv:creditCsv(w.rows)}));
process.stdout.write(JSON.stringify(out));
"""


def equal(actual, expected, key):
    if actual != expected:
        raise AssertionError(f"Credit mismatch for {key}")


def change(value, prior):
    if prior is None:
        return None
    pct = None
    if prior:
        pct = ((value - prior) * 100 / prior).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
    return {"previous": prior, "delta": value - prior, "percent": pct}


def dashboard_csv(rows):
    header = "month,originations_sgs_20701_brl_million,balance_sgs_20609_brl_million"
    return header + "\r\n" + "".join(f"{m},{'' if f is None else f},{s}\r\n" for m, f, s in rows)


def check():
    proc = subprocess.run(["node", "-e", BROWSER], cwd=ROOT, capture_output=True, text=True,
                          encoding="utf-8", check=True, timeout=30)
    browser = json.loads(proc.stdout, parse_float=Decimal)
    common = embedded("painel", "CREDIT")
    full = [[m, None, s] for m, s in embedded("painel", "CREDIT_EARLY")] + common
    equal(browser["common"], dashboard_csv(common), "common export")
    equal(browser["full"], dashboard_csv(full), "full export")
    stocks = {m: Decimal(s) for m, _, s in full}
    windows = [common[i:i+12] for i in range(len(common)-11)]
    groups = {"rolling": windows, "01": [r for r in windows if r[0][0].endswith("-01")],
              "07": [r for r in windows if r[0][0].endswith("-07")]}
    groups["stock"] = [[r for r in full if r[0][:4] == y] for y in sorted({m[:4] for m in stocks})]
    equal([len(g) for g in groups.values()], [178, 14, 15, 20], "number of periods")
    for mode, periods in groups.items():
        for js, rows in zip(browser[mode], reversed(periods), strict=True):
            key = mode, rows[-1][0]
            equal(js["rows"], rows, key)
            equal(js["csv"], dashboard_csv(rows), key)
            end = date.fromisoformat(rows[-1][0] + "-01")
            previous = end.replace(year=end.year - 1).isoformat()[:7]
            balance = stocks[rows[-1][0]]
            equal(js["balance"], balance, key)
            equal(js["stockChange"], change(balance, stocks.get(previous)), key)
            equal(js["priorEnd"], previous if previous in stocks else None, key)
            if mode == "stock":
                equal((js["total"], js["flowChange"], js["priorStart"]), (None, None, None), key)
                continue
            report = read_credit_window(browser["full"], end.year, end.month)
            total, prior = report.total_originations_brl_million, report.previous_originations_brl_million
            equal(js["total"], total, key)
            equal(js["flowChange"], change(total, prior), key)
            first = report.months[0].month
            prev_start = first.replace(year=first.year - 1).isoformat()[:7] if prior is not None else None
            equal(js["priorStart"], prev_start, key)
            equal((report.closing_balance_brl_million, report.previous_balance_brl_million),
                  (balance, stocks[previous]), key)
            # The Python writer uses ISO dates and LF. Verify both spellings and the reduced round trip.
            expected = js["csv"].replace("\r\n", "\n")
            expected = re.sub(r"^([0-9]{4}-[0-9]{2}),", r"\1-01,", expected, flags=re.M)
            equal(credit_csv(report), expected, key)
            selection = read_credit_window(js["csv"], end.year, end.month)
            equal(selection.months, report.months, key)
            equal((selection.previous_originations_brl_million, selection.previous_balance_brl_million),
                  (None, None), key)
    print("BCB credit parity: 178 rolling, 14 calendar, 15 July-June and 20 stock periods; 229 CSV exports.")


if __name__ == "__main__":
    check()
