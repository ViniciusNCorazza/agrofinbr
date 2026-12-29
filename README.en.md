# AgroFinBR

Experimental Python library for Brazilian public economic and agricultural data and reproducible farm-finance calculations. Python 3.10+, no runtime dependencies or API keys. [Portuguese documentation](README.md).

## Quick start

Install the published package from [PyPI](https://pypi.org/project/agrofinbr/):

```bash
python -m pip install agrofinbr
```

Alternatively, from the repository directory:

```bash
python -m pip install .
```

```python
from agrofinbr import sgs, sidra, farm_budget, loan_payment

# Hypothetical scenario with consistent quantity and currency units.
b = farm_budget(1000, 120, 75, 20000)
print(b.operating_result)  # 25000
print(b.break_even_price)  # 95
print(round(loan_payment(10000, 1, 12), 2))  # 888.49

rates = sgs('selic_meta', '2024-01-01', '2024-01-31')
rows = sidra('t/1612/n1/all/v/all/p/2024/c81/all')
```

The SGS client supports series identifiers, inclusive date ranges and bounded queries. The SIDRA client preserves raw values, dimensions and source units; missing markers are not silently interpreted as zero. Confirm all units and source metadata before comparing data. The budget and fixed-payment loan calculations are illustrative and exclude unentered costs and loan fees. The software is not investment advice.

Source references: [BCB](https://dadosabertos.bcb.gov.br/), [IBGE SIDRA](https://sidra.ibge.gov.br/), [PAM table 1612](https://sidra.ibge.gov.br/tabela/1612). MIT applies to software only; source data retains its own terms. Cite original sources when using data.

## Rural credit

```bash
agrofinbr credit-year 2024 --csv > rural_credit_2024.csv
agrofinbr credit-year 2025 --crop-year --csv > rural_credit_2025_26.csv
```

Uses official monthly BCB SGS series 20701 (directed rural credit originations to individuals) and 20609 (portfolio balance), in nominal BRL millions. The report sums originations and uses the closing stock in December. With `--crop-year`, enter the starting July year to report through the following June and use June’s closing stock. Partial years are rejected. See [methodology and source metadata](docs/credit.md).

## Multi-period local cash projects

Save and reopen versioned local plans, combine activity and debt
components, compare nominal periods and attach explicitly exported
CONAB state survey references via agrobr. [Schema and CLI](docs/project.md). Explicit `agrobr-fetch-conab` queries require a separately installed agrobr.

## Local cash budget integration

Explicit cash timing, seasonal debt-service components and idempotent
column-group replacement through the strict local CSV budget format.
See [workflow](docs/integration.md).

## Crop season budget

Hectare-based crop budget with marketed yield, three cost layers, unit
costs, break-even thresholds and downside scenarios.
Try the [Portuguese crop calculator](https://viniciusncorazza.github.io/agrofinbr/safra.html) or see [methodology](docs/crop-season.md).

## Farm budget stress tests

```bash
agrofinbr stress 1000 120 75 20000 --html > scenarios.html
```

The portable HTML report compares five illustrative farm scenarios using a common zero-centered operating-result chart and a table of assumptions. The report requires no internet connection. Custom shocks are available through the Python API; see [scenario documentation](docs/scenarios.md).

## Practical livestock and seasonal credit

Finishing gain cost, detailed dairy cost layers, per-hectare custom hire
conversion and seasonal repayment with initial grace-interest options.
See [methods](docs/practical.md) and [proposed user testing](docs/user-validation.md).

## Livestock economics

The source tree includes deterministic cattle finishing and dairy-period budgets. The feedlot model distinguishes live weight from carcass weight, includes actual animal-days and acquisition costs, and computes gross break-even selling price. The dairy model distinguishes produced and marketed milk and computes liters per lactating cow per day and costs per marketed liter. Try the [Portuguese livestock browser calculator](https://viniciusncorazza.github.io/agrofinbr/pecuaria.html) or see [methodology and example](docs/livestock.md). Included in the published 0.5.0 package.

## Investment appraisal and financing

Evaluate periodic cash flows, NPV, conventional IRR, simple and discounted payback; compare same-horizon projects; generate fixed-rate PRICE or SAC schedules. Nonconventional IRR is intentionally not returned. No fees or contractual terms are inferred. CSV export for cash flows and installments is available in the 0.5.1 source tree and browser demo. Try the [Portuguese browser demo](https://viniciusncorazza.github.io/agrofinbr/investimentos.html) or see [methodology](docs/investment.md) and [comparison example](examples/investment_comparison.py). Included in the published 0.5.0 package.

## Seasonal cash liquidity and debt-service analysis

A twelve-month cash budget separates cash coverage of debt from monthly liquidity, cash reserves and financing inflows. Deterministic revenue and cost stresses expose seasonal shortfalls even when annual coverage exceeds one. It is not a credit score or a lending decision. Try the [browser simulator in Portuguese](https://viniciusncorazza.github.io/agrofinbr/liquidez.html) or see [methodology and example](docs/cashflow.md).

## Monte Carlo operating risk

Bounded triangular inputs, explicit price/quantity rank coupling, reproducible
simulation, downside frequency and quantiles, and paired system comparison.
Results are conditional on assumed distributions, not empirical forecasts.
Try the [Portuguese browser simulator](https://viniciusncorazza.github.io/agrofinbr/risco.html) or see [methodology](docs/risk.md) and [quality roadmap](docs/roadmap.md).

## Local budget CSV interchange

Import a fixed-schema UTF-8 monthly budget locally. Validation rejects extra
columns, missing or out-of-order months, formulas, negative values and
ambiguous numeric formats. Export the input template or analyze the base
and stress scenarios via the CLI or the [local browser simulator](https://viniciusncorazza.github.io/agrofinbr/liquidez.html). See [CSV contract](docs/budget-csv.md).

## Economic cost layers and partial budgeting

Calculate effective operating, total operating and full economic costs,
gross/net margins and economic profit; straight-line depreciation and
explicit own-capital opportunity costs; incremental partial budgets.
Try the [Portuguese browser tool](https://viniciusncorazza.github.io/agrofinbr/custos.html) or see [methodology and examples](docs/economics.md).

## Whole-farm budgets and financial diagnosis

Consolidate enterprises, eliminate internal transfers and allocate shared costs
with exact cent reconciliation. Annual balance-sheet and income-based ratios,
local JSON interchange, no lending score. Try the [Portuguese browser tool](https://viniciusncorazza.github.io/agrofinbr/propriedade.html) or see [methodology](docs/whole-farm.md).

## Machinery ownership and custom hire

Metric field capacity, annual ownership and operating costs, equivalent
custom-hire costs, and equal-cost hours with optional capacity limit.
Try the [Portuguese browser tool](https://viniciusncorazza.github.io/agrofinbr/maquinas.html) or see [methodology and CLI](docs/machinery.md).

## Resource allocation and land-use payments

Small continuous linear programs with exact primal/dual certificates,
minimum-plan shortfalls and finite activity bounds. Compare economic
land payments in cash, product-unit equivalents and gross revenue shares.
Try the [Portuguese browser tool](https://viniciusncorazza.github.io/agrofinbr/planejamento.html) or see [methodology](docs/planning.md).

## Integrated browser dashboard

[Open the dashboard (Portuguese)](docs/painel.html#historico) to compare
consecutive years for Brazil or a state offline. The embedded IBGE series
support 22,819 pairs with at least one shared indicator. Save a standalone
HTML report with public figures and source units. Import a regional
JSON report for municipalities. The 2024 demonstration remains separate.

## Regional benchmarks

Annual indicators for 81 crop categories, cattle and milk from official IBGE SIDRA,
with validated geography, dimensions, units, prior-year comparison and
derived yield or implied production unit values, with local CSV and static HTML reports. These are not market quotes.
See [regional methodology](docs/regional.md).

## Development

```bash
python -m pip install -e .
python -m unittest discover -s tests -v
```

The library is experimental; unit tests mock API responses. A separate public-data integration workflow checks live BCB and IBGE access. See the Portuguese README for full examples and limitations.

Version 0.16.0 was published to PyPI on 2026-12-08. Version 0.17.0 is prepared for publication; check PyPI for the currently published version. See [security](SECURITY.md) and [privacy](PRIVACY.md). See [distribution validation](docs/publishing.md). Try the [browser calculator](https://viniciusncorazza.github.io/agrofinbr/) without installing Python.

See [decision model methodology](docs/decision.md) for illustrative insurance, terminal price protection, user-provided feed budgets and comparable benchmarks; dated debt schedules are described in [project integration](docs/project.md).

## Integrated farm decision models (development)

Joint operating-result risk with explicit common-shock weights, illustrative
patrimonial settlement liquidity, and a local printable project report.
See [methodology and examples](docs/integrated-differentials.md). These are
not calibrated risk forecasts or legal inheritance calculations.

[Local browser tools](https://viniciusncorazza.github.io/agrofinbr/continuidade.html) include printable scenarios in Portuguese.

## Multi-case farm study (development)

Combine up to four existing cash projects and optional, separately scoped risk and patrimonial assumptions. Export a local comparison report for producers or analysts. [File format and commands](docs/study.md).

The multi-case study also has a local browser comparison page, with no Python installation required: [Compare scenarios](https://viniciusncorazza.github.io/agrofinbr/comparar.html). A voluntary pilot protocol prioritizes core cost, cash and credit tasks; no external participant results are claimed.

Market and cycles: [local dashboard](https://viniciusncorazza.github.io/agrofinbr/mercado.html) and [data provenance and methods](docs/market.md). The proposed 0.17 static web archive contains 309,733 observations across 417 independently identified physical-price series, with prices for 34 of 63 catalog entries, exact-date trade ratios, official crop progress and 118 IBGE cattle slaughter quarters, 389 IPCA index months, explicit optional local acquisition and confirmed calculator references. The DERAL local converter covers 38 monthly series and 12,345 observations. No live public feed or automated price forecast.


ANP diesel (development): [local converter and audit](scripts/convert_anp_diesel.py) of official average retail prices for Brazil, regions and states, weekly and monthly. The twelve source files passed individual validation (77,467 observations on 2026-12-09); the combined audit and redistribution review are separate. ANP data are excluded from the public archive counts above. See [coverage and source decisions](docs/market-data-017.md).
