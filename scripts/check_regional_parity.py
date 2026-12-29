"""Replay embedded IBGE pairs through the Python API and dashboard without network."""
from dataclasses import asdict
from decimal import Decimal
import json
from pathlib import Path
import re
import subprocess
from unittest.mock import patch

from agrofinbr import SidraRow, regional_benchmark, regional_html
from agrofinbr.regional import _CROPS, _PERENNIALS, _first_crop_year
from check_production_history import END, embedded, unit

ROOT = Path(__file__).resolve().parents[1]
BROWSER = r"""
const fs=require("node:fs"),vm=require("node:vm"),readline=require("node:readline");
const assert=require("node:assert/strict"),ctx={module:{exports:{}},TextEncoder};
const html=fs.readFileSync("docs/painel.html","utf8");
vm.runInNewContext(html.match(/<script>([\s\S]*?)<\/script>/)[1],ctx);
const {historyPair,parseReport}=ctx.module.exports;
const fmt=new Intl.NumberFormat("pt-BR",{minimumFractionDigits:2,maximumFractionDigits:2});
const show=n=>n==null?"—":fmt.format(Math.abs(n)<.005?0:n);
(async()=>{
 let total=0,cells=0;
 for await(const line of readline.createInterface({input:process.stdin})){
  const [category,report,expected]=JSON.parse(line);
  const imported=parseReport(JSON.stringify(report));
  const pair=historyPair(category,imported.code,imported.year);
  assert.equal(pair.url,imported.url);
  assert.equal(pair.product,imported.product);
  const local=[],file=[];
  for(const [i,m] of pair.metrics.entries()){
   const other=imported.metrics[i];
   assert.equal(m.key,other.key);
   local.push(show(m.previous),show(m.current),show(m.displayChange));
   file.push(show(other.previous),show(other.current),show(other.change));
  }
  assert.deepEqual(local,expected,pair.url);
  assert.deepEqual(file,expected,pair.url);
  total++;cells+=expected.length;
 }
 assert.deepEqual([total,cells],[22819,393942]);
 console.log(total,"regional pairs and",cells,"HTML cells match after JSON import and offline comparison.");
})().catch(e=>{console.error(e);process.exitCode=1;});
"""


def reports():
    physical = embedded("painel", "PRODUCTION")
    money = {**embedded("painel", "PAM_VALUES"), **embedded("painel", "PPM_VALUES")}
    places = embedded("painel", "PLACES")
    products = {**_CROPS, **_PERENNIALS, "milk": "2682", "cattle": "2670"}
    for name, category in products.items():
        first = 2000 if name in ("milk", "cattle") else _first_crop_year(name)
        variables = {"milk": ("106", "215"), "cattle": ("105",)}.get(name, ("216", "214", "215"))
        for code, columns in physical[category].items():
            series = list(columns)
            if category in money:
                series.append([int(x) if x.isdigit() else x or "..." for x in money[category][code].split(",")])
            previous = []
            for year in range(first, END + 1):
                current = []
                for variable, column in zip(variables, series, strict=True):
                    raw = column[year - END - 1]
                    fields = {"D1C": code, "D1N": places[code], "D2C": variable,
                              "D3C": str(year), "D4C": category}
                    current.append(SidraRow(Decimal(raw) if isinstance(raw, int) else None,
                                            str(raw), unit(variable, category), fields, {}))
                if any(a.value is not None and b.value is not None for a, b in zip(previous, current)):
                    # Deliberately deliver the two years in reverse order.
                    with patch("agrofinbr.regional.sidra", lambda path, **kw: current + previous):
                        report = regional_benchmark(name, code, year)
                    table = regional_html(report).split("</table>", 1)[0]
                    cells = re.findall(r"<td>([^<]+)</td>", table)
                    # Each row has a code for the unit and three numeric cells.
                    yield [category, asdict(report), [v for i, v in enumerate(cells) if i % 4]]
                previous = current


if __name__ == "__main__":
    # Stream to one Node process so the complete derived dataset is never buffered.
    with subprocess.Popen(["node", "-e", BROWSER], cwd=ROOT, stdin=subprocess.PIPE,
                          text=True, encoding="utf-8") as process:
        with process.stdin as stream:
            for entry in reports():
                print(json.dumps(entry, default=str, separators=(",", ":")), file=stream)
    if process.returncode:
        raise SystemExit(process.returncode)
