# Changelog

## Unreleased (0.18 development; no package publication)

- Show annual milk output per milked cow and changes in cow counts for
  all 700 offline milk comparisons, with separate IBGE sources in the
  dashboard and saved report. Keep file imports independent.

- Open either usable year of an offline crop comparison in a separate
  planning tab. The guide recalculates yield in the selling unit and waits
  for confirmation. No private farm inputs are transferred.

- Save a printable, offline IBGE comparison from the dashboard, including
  original units and missing markers. Align regional HTML rounding across
  Python and the browser, including growth calculated from ratios.

- Compare consecutive IBGE years offline from the dashboard history, with
  exact percentage rounding, 22,819 usable pairs and a return shortcut.
  Protect manual inputs and imported reports when switching references,
  including edits made while a file is loading.

- Enable earlier annual comparisons for 32 perennial crops in the regional
  API, CLI and dashboard importer. Group SIDRA audits by comparable units.

- Add 25 years of IBGE watermelon and melon data to the dashboard, guide,
  regional API and sales reconciliation. Refresh 370 weekly prices through
  December 21 and apply 14 source revisions with explicit consent for saved plans.

- Save a self-contained credit report directly from the dashboard for any
  of 227 periods, with monthly comparisons against the same month a year
  earlier and a shortcut in the offline evaluation package.

- Refresh BCB rural credit through November 2026, reconcile four changes
  to August and October and record both sets of figures for comparison.

- Add rolling rural credit reports through any completed month using
  BCB series or an offline dashboard CSV. Compare twelve-month flows
  and same-month balances with separate checks for missing and zero bases.

- Check period boundaries, totals and closing balances in credit HTML
  reports. Preserve monthly shares under low decimal precision and keep
  dates and amounts readable in credit and reconciliation reports.

- Extend Brazilian and state-level IBGE histories for 31 perennial crops
  back to the first comparable series, as early as 1974. Add 2,727 farm
  plan yield references while keeping prior plan editions readable.

- Compare 177 rolling twelve-month credit periods and monthly portfolio
  balances since March 2007. Export the selected period or all 236 months
  while preserving the existing 188-month CSV and missing originations.

- Add standalone printable HTML report `rural_credit_report_html` and
  `agrofinbr credit-year --html [--title]` CLI support (for both calendar
  years and `--crop-year`), preserving nominal BRL millions (`R$ mi`) and
  explicitly separating flow originations (SGS 20701) from portfolio stock
  balances (SGS 20609).

- Add standalone printable HTML report `reconciliation_report_html` and
  `agrofinbr reconcile --html [--title]` CLI support (`R15`/`R07`),
  preserving legacy 10-argument summaries without inventing missing
  exposure calendars, and include `.warn` CSS in `price_protection_report_html`.

- Enforce explicit UTF-8 (and LF writes in `sync_interface.py`) when
  reading/writing `docs/*.html` in `scripts/sync_interface.py` and
  `scripts/check_production_history.py` on Windows (`PYTHONUTF8=0`).

- Keep the ten-argument `Reconciliation` constructor compatible and
  reject incomplete exposure exports from legacy summaries.

- Make offline evaluation ZIPs reproducible with matching inputs and
  tooling. Print SHA-256 and support read-only `--verify` checks against
  the current tree. Open the soybean and milk comparisons from the start page.

- Compare annual milk output per milked cow across Brazil and states
  from 1974 to 2025. Open the selected year from the plan, compare farm
  production locally, and export the public inputs and ratio.

- Compare annual production values for six livestock products and 23
  aquaculture categories in current or constant BRL. Export original
  quantities, units, source totals and calculated values. Keep the full
  chart and the active selection visible on paper.

- Keep unsaved project edits when opening reference tools from the form.
  Open the matching corn or cattle example using only its contract code.

- Trace physical receipts, covered volumes and signed futures payments
  by lot. Compare monthly balances with and without futures, highlight
  the largest extra reserve shortfall and export a separate audit CSV.

- Open the same IBGE crop, territory and year from the plan or its saved
  assumptions. Show the underlying annual totals and explicit gaps without
  placing private inputs in the link.

- Compare annual production values in 2025 purchasing power using full
  years of national IPCA data from the market page. Keep the nominal
  default and export both index sums with the original values.

- Add offline IBGE annual production values for 79 crop categories across
  Brazil and all 27 states. Show nominal totals and per-hectare and
  per-tonne ratios, preserving missing markers and reported zeros in CSV.

- Convert a net package price to the selling unit of any of the 67 crops.
  Preview the revenue difference caused by cent rounding and confirm before
  replacing an existing price.

- Carry single-month forecasts for all 69 activities into the sales
  worksheet. Keep existing lines when adding another sale from the same
  plan and restrict futures to grain corn and beef cattle.

- Add 51 crops sold by kilogram to farm planning with search, regional
  links and 18,062 more historical yields. Recheck the 15 producer price
  files and preserve older plans when the Minas Gerais corn quote changes.

- Open all seven farm examples directly from the offline start page.
  Keep file import available, verify each embedded plan against its JSON
  and distinguish repository-only documents from files in the ZIP.

- Filter local crop costs by state and reference year. Flag matching
  sheet identities before selection and show year and state differences
  in printed plans. Include the applied cost state and month in margin
  exports when a plan uses a cost reference.

- Add oranges, canola, sunflower seed and castor beans to the guided
  plan. Carry 1,491 more regional yields and 512 weekly producer prices
  into the guide, retaining the entire first edition. Support three
  more local cost reports and an orange farm evaluation example.

- Compare break-even yields with annual IBGE PAM regional averages for
  2016–2025. Keep missing years visible, separate scenario thresholds,
  print the details and export the selected region without editing the plan.

- Open three verified Paraná DERAL workbooks locally in Market. Keep
  producer and wholesale series separate, report missing months and
  reconcile overlapping prices for soybean meal and two egg grades.
  Preserve the 40.8 kg mass unit independently of packaging.

- Compare purchase dates and fixed monthly payments against the entire
  remaining cash calendar. Report earlier shortfalls separately, retain
  the individual scenarios and export the alternatives as CSV.

- Read the verified December 14 Prohort daily CSV locally in Market.
  Keep wholesale quotes separate from farm prices and preserve per-unit
  prices in browser and Python exports. Correct the published price count.

- Break down the peak cash reserve shortfall into the minimum additional
  amount at opening and each monthly close. Compare separate scenarios in
  the guided plan, print the schedule and export it without booking debt.

- Show planned and simulated margins alongside reserve shortfalls and
  their timing in the guided farm plan. Keep invoice cash separate and
  restore the selected sections after printing the complete result.

- Connect producer prices, regional yields, local cost comparisons and
  the farm plan. Show break-even output, margin relative to costs,
  qualifying historical dates and a printable cash summary. Preserve
  reviewed values in old plans and require confirmation for revisions.
- Add annual IBGE milk per cow comparisons, a one-click soybean and
  dairy scenario and six plans in the offline evaluation package.

- Refresh 15 Conab price files via Painel Commodities, adding 151 weekly
  observations and recording a Maranhão rice revision. Offer 8,808
  producer prices across 12 guided activities with separate sources,
  exact kg-to-tonne conversion and a Paraná soybean example.
- Preserve the computed plan when a cost basis change is cancelled.
- Compare activity margins and contributions to the lowest simulated
  cash balance. Export planned and simulated values as CSV.
- Preserve results while browsing IBGE and Conab data. Compare yields
  and count weekly prices covering planned costs separately by state.
- Combine livestock feed increases with price and output scenarios in
  farm cash flow. Show month-by-month balances and use directional
  rounding for minimum sale prices and feed budgets.
- Flag dairy worksheet identity conflicts and repeated cost columns
  without treating reconciled amounts as verified farm references.
- Allow itemized spending and show minimum sales volume for all 14 farm
  activities. Compare eight crops against validated local Conab cost
  references without posting those costs to cash flow.
- Import reviewed Incaper ES bulletins locally and preserve the intended
  product when opening multi-product files. No Incaper prices are bundled.
- Add 23 aquaculture histories, Brazilian rural credit flows and balances,
  eight guided crops and 400 selectable producer quotations. Compare
  prices to unit costs and livestock budgets to feed expense changes.
- Date contracts and resales, preserve prior guide formats and package
  the full site with examples and verified local market archives.
- Record agreed cancellations of undelivered contract quantities by month.
  Reconcile current and carried commitments with inventory, export dated
  changes and preserve invoices, cash and earlier cutoffs.
- Add 57 IBGE crop histories and compare farm yield against a selected
  region and year. Validate regional ratios against exact fractions.
- Reserve contracted volume before the first shipment. Carry obligations
  into the next plan, prefill shipment details and reconcile spot sales.
- Separate own use and transfers out of reserved stock from losses and
  deliveries. Compare counts without changing invoices or cash, and keep
  the existing CSV layout until an additional quantity is recorded.
- Reconcile monthly losses and optional physical counts for carried contracts.
  Retain later stock records when reviewing earlier months and export a
  dated history without posting discrepancies to cash or inventory.
- Compare shared opening inventory less shipments and losses against
  outstanding commitments by product. Export shortages separately and
  distinguish missing counts from zero without changing cash forecasts.
- Carry outstanding delivery obligations independently of unpaid invoices.
  Track subsequent shipments and receipts without copying stock or sales.
  Export the remaining quantities separately from receivable instalments.
- Reconcile fixed-price contracts against partial deliveries, spot sales
  and invoice payments. Keep cash unchanged when linking an invoice,
  flag duplicate delivery references and show contract IDs in the CSV.
- Carry unpaid instalments into the next twelve-month plan, preserving
  their origin and new payments without duplicating sales or cash.
- Track invoices and opening receivables, allocate partial payments to
  instalments, flag overdue balances and compare replacement cash flows.
  Preserve monthly guide files and export a separate V2 cash project.

- Fix spurious losses and gains at break-even in fixed risk budgets and
  portfolios. Add a five-field price scenario and responsive chart labels.
- Explore 38 IBGE production categories offline. Carry regional yields
  into farm plans, plan both coffee species and choose which sale to reconcile.

- Start a guided farm plan with production, price and costs. Add optional
  cash timing, financing, investment, blocked collateral, price and output
  stress, partial deliveries, outstanding receipts and plan versus actuals.
  Reuse the forecast directly in the existing detailed project, save a
  local copy and print a short report.

- Reconcile fixed and unpriced sales, split monthly short futures adjustments
  from their remaining settlement and eliminate matching internal transfers.
  Compare physical and hedged cash, reopen local worksheets, print results
  and export cash budgets from the browser or the reconcile command.

- Import dated activity calendars from crop and livestock budgets into a
  selected farm period. Preview the change, preserve debt and check every month.
- Compare the peak reserve shortfall with each activity removed separately.
  Reuse the largest feasible receipts drop in a sales scenario.
- Add 12 permanent crop categories from IBGE PAM 1613 on demand, including
  separate coffee species. Audit the published total and report differences.

- Organize all 18 standalone pages around farm decisions, with searchable
  shortcuts, shared navigation and task-specific views that retain inputs.
- Carry reviewed crop estimates into a 12-month cash budget, compare a
  single seasonal payment, print the result and reopen dated flows in Project.
- Simplify monthly editing and livestock indicators, add confirmed risk
  assumption copying and test the shared interface and balance reconciliation.

- Consolidate #16–#23 for review against main without changing the package version. Retain #5's market features through the maintained implementations.
- Transfer reviewed livestock cash schedules into the farm project and compare activity-specific price, volume, expenses and delayed sales against dated debt. Save and replay comparisons locally. Honor zero initial balances and label fictional farm examples.
- Extend regional reports and dashboard imports to eight additional PAM crops. Validate all state-level annual pairs from 2000–2025 without bundling the data.

- Compare seasonal loans with monthly project cash flows. Report the first funding gap and peak need after initial equity. Reconcile seasonal grace, exact half-cent ties, dated CSV, and operating cash in both engines.

- Reconcile monthly asset and equity cash flows with the dated SAC or Price schedule. Guard against lossy numeric input, partial horizons and duplicate disbursement choices. Fix half-cent installment rounding and compare both engines with independent rational calculations.

- Fix discounted payback at exact break-even and prevent a remaining cash deficit from being treated as recovery. Show sustained recovery and the peak funding gap with its first period. Align CSV rounding with the investment and loan tables, improve mobile comparison, and check both engines against exact rational cash flows.
- Preserve the rice grade when transferring a BRL reference from Mercado to Safra. Show the target unit and converted price before confirmation in all three calculators. Enforce the same deferred-price restriction on direct reference links.

- Integrate PR #15 at `1795b80` on main. Port the commercial-level filter and complete nominal CSV from PR #5 to the current Market viewer, including on-demand CEPEA archives and local offline histories.
- Document the reconstruction of the 2004 Londrina wheat operating and total costs, including how the extra cent in the fixed-cost subtotal propagates through the reported BRL/t amounts.
- Read the explicit hectare and tonne columns in historical three-unit wheat tables. Reconcile four more Cascavel and five more Londrina worksheets. Record the excluded sack header and independently validate the coordinates of all three cost layers.

- Reconcile six historical Conab wheat worksheets in their original BRL/t unit for local use. Recognize split participation headers and verify standalone municipality and state against the sheet name and harvest year. Flag monetary headers on multiple rows in native tonne reports.

- Refresh the embedded Brazilian IPCA index through November 2026, check SIDRA unit and territory metadata and isolate index normalization from caller precision. Verify nominal and inflation-adjusted prices separately.
- Add July–June reporting for directed rural credit to individuals using BCB SGS 20701 and 20609. Preserve the calendar-year interface and reject duplicate monthly rows, unexpected observation dates and unsafe numeric formats for both series.

- Require an explicit covered event in the insurance CLI and preserve that assumption in JSON, the browser model and the printable report. Match BRL display rounding at half-cent ties across reports, including rational planning results. Verify the 13-file Conab normalization matrix against the official downloads and verify the internal subtotals for the four outstanding coffee worksheets.

- Cycle 33 (`feature/decision-cli-and-protection-html`, `R07`): add `price_protection_report_html` in `src/agrofinbr/reporting.py` (exported in `src/agrofinbr/__init__.py`) and add CLI subcommands `agrofinbr insurance`, `agrofinbr price-protection`, and `agrofinbr feed-budget` with JSON output and `--html`/`--title` flags in `src/agrofinbr/cli.py`, covered by unit and `PYTHONUTF8=0` CLI subprocess tests in `tests/test_decision.py` plus `docs/integration.md`, leaving all 18 static HTML pages unchanged byte-for-byte.

- Fast-forward integrate `feature/decision-html-reports-and-cepea-audit` (`6dad4bd`, confirmed 3/3 GREEN in GitHub Actions: Browser `48618348796`, Unit `48618348975`, Privacy `48618348800`) into `main` with maintainer authorization (`816534c..6dad4bd`), bringing Cycle 32's `insurance_report_html` and `feed_budget_report_html` plus live CEPEA `citros`/`acucar` discovery documentation (**404/404** Python tests) without altering `pyproject.toml` `0.17.0` or publishing to PyPI; sync `HANDOFF.md`, `PROJECT_STATE.md`, `ROADMAP.md`, and `CHANGELOG.md` post-merge and clean up the merged branch.

- Cycle 32 (`feature/decision-html-reports-and-cepea-audit`, `R06/R07`): add standalone printable HTML reports `insurance_report_html` and `feed_budget_report_html` in `src/agrofinbr/reporting.py` (exported in `src/agrofinbr/__init__.py`, enforcing strict `default-src 'none'` CSP, pt-BR 2-decimal `tabular-nums`, keyboard-focusable `.scroll` regions, standardized `#insurance-chart` signed bars, and `"Não aplicável"` undefined handling), cover both in `tests/test_decision.py`, document live `scripts/discover_cepea_prices.py` findings (`citros` returns no anonymous `/indicador/series/` XLS links while `acucar` `id=53`/`308` are already integrated in `docs/market-data/`) in `DATA_SOURCES.md` and `docs/integration.md`, leaving all 18 static HTML pages unchanged byte-for-byte.

- Fast-forward integrate `feature/hardening-r05-r08-r09-r11` (`f14d750`, confirmed 3/3 GREEN in GitHub Actions: Browser `48612665355`, Unit `48612665728`, Privacy `48612665708`) into `main` with maintainer authorization (`36ab15a..f14d750`), bringing Cycle 31's permanent HTML accessibility guard across all 18 pages, 6 mathematical review-protocol oracles (`tests/test_review_protocol_oracles.py`), verified ANP `CC BY-ND 3.0` / CEPEA `CC BY-NC 4.0` licensing documentation, and CLI/`pyproject.toml` (`0.17.0`, zero dependencies) audit (**402/402** Python tests) without publishing to PyPI; sync `HANDOFF.md`, `PROJECT_STATE.md`, `ROADMAP.md`, and `CHANGELOG.md` post-merge and clean up the merged branch.

- Cycle 31 (`feature/hardening-r05-r08-r09-r11`, `R05/R06/R08/R09/R11`): add permanent HTML accessibility structure regression test `test_all_18_pages_accessibility_structure` across all 18 `docs/*.html` pages (`tests/test_data_and_site_integrity.py` — zero skipped heading levels, zero duplicate DOM IDs, explicit `<button type>`, `<img>` `alt`, `<nav>` `aria-label`, accessible `<svg>`), add independent methodological oracle suite `tests/test_review_protocol_oracles.py` verifying all 6 reference cases from `docs/review-protocol.md` (credit, insurance, price protection, feed, benchmark, and linear planning), document verified ANP `CC BY-ND 3.0` restriction on derived redistributions and CEPEA `CC BY-NC 4.0` candidates (Laranja Indústria, Açúcar Cristal) in `DATA_SOURCES.md` and `docs/market-data-017.md`, and audit CLI/`pyproject.toml` (`0.17.0`, zero dependencies) without bumping version or publishing to PyPI (**402/402** Python tests passing).

- Fast-forward integrate `feature/polish-remaining-forms-r08` (`65b5d61`, confirmed 3/3 GREEN in GitHub Actions: Browser `48608886891` across 90 viewports including 320px/375px CDP, Unit `48608886846`, Privacy `48608886757`) into `main` with maintainer authorization (`2b6458c..65b5d61`), publishing Cycle 30's unified `.field-group` cards and defensive mobile CSS across all 12 interactive calculators without altering `pyproject.toml` `0.17.0` or publishing to PyPI; sync `HANDOFF.md`, `PROJECT_STATE.md`, `ROADMAP.md`, and `CHANGELOG.md` post-merge and clean up the merged branch.

- Cycle 30 (`feature/polish-remaining-forms-r08`, `R08`): extend thematic `.field-group` cards (including `details.field-group`, `min-width:0;max-width:100%`, and `input[type="file"]{max-width:100%}`) across `docs/propriedade.html`, `docs/continuidade.html`, `docs/safra.html`, and `docs/liquidez.html` (HTML/CSS only, zero `<script>` changes, preserving all CSP `sha256` hashes and `comparar.html` pre-DOM `MODULE MODEL` parity byte-for-byte), bringing all 12 interactive calculator pages onto the unified `.field-group` architecture.

- Fast-forward integrate `feature/projeto-example-case` (`c9e9656`, confirmed 3/3 GREEN in GitHub Actions: Browser `48604585294`, Unit `48604585305`, Privacy `48604585497`) into `main` with maintainer authorization (`fd8b57e..c9e9656`), publishing Cycle 29's didactic filled example scenario & one-click clear in `docs/projeto.html` and the `docs/pecuaria.html` `Animal-dias` lockup fix above 99 sold animals without altering `pyproject.toml` `0.17.0` or publishing to PyPI; sync `HANDOFF.md`, `PROJECT_STATE.md`, `ROADMAP.md`, and `CHANGELOG.md` post-merge and clean up the merged branch.

- Fix `docs/pecuaria.html` beef feedlot `Animal-dias (opcional)` lockup when increasing `Animais alojados` / `Animais vendidos` above 99: automatically clear the untouched `9950` example value (falling back to `alojados × dias`) whenever `placed`, `sold`, or `days` changes (preserving initial `9950` load and `reset()`), add explicit range error message in `beefCalc`, and recalculate CSP `sha256` hash.

- Cycle 29 (`feature/projeto-example-case`, `R08/R09`): add didactic filled example scenario (`#farm-build-example`, covering all 24 crop, livestock, credit, investment, administrative, and tax/withdrawal choices with illustrative cash-flow profiles aligned to Conab, IMEA, Embrapa, and CNA/Senar public reference ranges plus transparent provenance banner `#farm-example-note`) and one-click reset (`#farm-clear-values`, zeroing all monthly cells in the active period so users can enter their own farm data) inside `#farm-builder` in `docs/projeto.html`, recalculating CSP `sha256` while preserving `#farm-build` empty-structure behavior and `comparar.html` pre-DOM `CASH MODEL` parity byte-for-byte.

- Fast-forward integrate `feature/form-clarity-r08` (`27e1580`, confirmed 3/3 GREEN in GitHub Actions: Browser `48565749016`, Privacy `48565749753`, Unit `48565749117`) into `main` with maintainer authorization (`7371c14..27e1580`), bringing Cycles 27–28 thematic `.field-group` form chunking across all 8 long-form calculators to `main` and GitHub Pages without altering `pyproject.toml` `0.17.0` or publishing to PyPI; sync `HANDOFF.md`, `PROJECT_STATE.md`, `ROADMAP.md`, and `CHANGELOG.md` post-merge and clean up the merged branch.

- Cycle 28 (`feature/form-clarity-r08`, `R08`): extend thematic `.field-group` form chunking with explanatory hints to `docs/decisoes.html` (`1A`–`1B` insurance, `2A`–`2C` protection), `docs/maquinas.html` (`2A`–`2C` machinery cost & usage), `docs/planejamento.html` (`1A`–`1C` linear optimization, `2A`–`2C` land payments), and `docs/projeto.html` (wizard groups + `2A`–`2B` period & assumptions), editing HTML/CSS only while keeping every `<script>`, CSP `sha256` hash, DOM ID, calculation, and `comparar.html` model sync intact.

- Cycle 27 (`feature/form-clarity-r08`, `R08`): organize long calculator forms into thematic `.field-group` cards with explanatory hints across `docs/custos.html` (`1A`–`1D` for COE/COT/CT), `docs/investimentos.html` (`2A`–`2B` for financing + dated export, `3A`–`3B` for seasonal credit + cash export), and `docs/pecuaria.html` (`1A`–`1D` beef, `2A`–`2B` quick dairy, `3A`–`3C` detailed dairy via `setup()`), recalculating `docs/pecuaria.html` CSP `sha256` digest while preserving all calculation logic, DOM IDs, attributes, 2-decimal formatting, and zero-script hashes on `custos.html` and `investimentos.html`.

- Fast-forward integrate `feature/conab-cost-reconciliation-r03` (`a54c5c8`, integrating PR #14 `bc0a63b`, R03 Conab quarantine diagnostics, Cycles 22–23 HTML reports and `N05`–`N09` Decimal `copy_abs()` fixes, and Phases 1–3 Agro Institucional Limpo redesign across all 18/18 static pages) into `main` with maintainer authorization (`8505bce..a54c5c8`), triggering `main` CI workflows and GitHub Pages rebuild without altering `pyproject.toml` `0.17.0` or publishing to PyPI; sync `HANDOFF.md`, `PROJECT_STATE.md`, `ROADMAP.md`, and `CHANGELOG.md` post-merge and clean up the merged feature branch.

- Complete Phase 3 of the Agro Institucional Limpo visual and navigation redesign across the final 9 pages (`docs/propriedade.html`, `docs/projeto.html`, `docs/atividades.html`, `docs/planejamento.html`, `docs/maquinas.html`, `docs/comparar.html`, `docs/decisoes.html`, `docs/risco.html`, and `docs/continuidade.html`), bringing all 18/18 static site pages to the unified 5-pillar fixed desktop sidebar (`>= 960px`, 264 px) + collapsible mobile `#nav-drawer` (`< 960px`), `#F4F6F8`/`#FFFFFF`/`#1B5E20` palette, bottom-aligned `.fields` grids, `.secondary` buttons, and recalculated CSP `sha256` hashes while preserving 100% of calculation logic, `comparar.html` model sync, DOM IDs, and 2-decimal display guards.

- Apply Phase 2 of the Agro Institucional Limpo visual and navigation redesign across `docs/safra.html`, `docs/pecuaria.html`, `docs/liquidez.html`, `docs/investimentos.html`, `docs/custos.html`, and `docs/mercado.html`: add the 5-pillar fixed desktop sidebar (`>= 960px`, 264 px) and collapsible mobile `#nav-drawer` (`< 960px`), soft neutral canvas `#F4F6F8`, pure white cards, `#1B5E20` primary actions, `.secondary` buttons, bottom-aligned `.fields` grids, and pill `.subnav` section jumps on `pecuaria.html`, while keeping `mercado.html`'s auxiliary `SKIP_HASH` script byte-for-byte intact for `scripts/build_market_offline.py`, recalculating CSP `sha256` hashes, and preserving 100% of calculation logic, DOM IDs, and 2-decimal display guards.

- Launch Phase 1 of the Agro Institucional Limpo visual and navigation redesign across `docs/hedge.html`, `docs/painel.html`, and `docs/index.html`: replace flat link rows with a 5-pillar fixed desktop sidebar (`>= 960px`, 264 px) and collapsible mobile drawer (`< 960px`, `<details id="nav-drawer">` synced with `#skip-main`), adopt soft neutral canvas `#F4F6F8`, pure white cards, `#1B5E20` forest-green primary actions, outlined `.secondary` buttons, and bottom-aligned `.fields` grids; reorganize the 16 inputs in `docs/hedge.html` into 4 thematic blocks (`2A` exposure, `2B` price scenario, `2C` option hedge, and collapsible `2D` fees/margin/cash stress) with clearer Brazilian agribusiness labels while preserving 100% of calculation logic, DOM IDs, 2-decimal display guards, `module.exports`, and recalculated CSP `sha256` hashes.

- Harden remaining caller-context `Decimal` `abs(...)` boundary checks (`N05`–`N09`) by switching to `.copy_abs()` across `src/agrofinbr/hedge.py`, `src/agrofinbr/wholefarm.py`, `src/agrofinbr/study.py`, `src/agrofinbr/regional.py`, and `src/agrofinbr/reporting.py` (`_money`), and cover them under low caller precisions (`prec=3`/`prec=7`) in `tests/test_numeric_boundaries.py`. Add standalone printable HTML report `seasonal_credit_report_html` (`src/agrofinbr/reporting.py`, exported in `src/agrofinbr/__init__.py`) and `--html`/`--title` CLI support on `agrofinbr seasonal-credit` (`src/agrofinbr/cli.py`), enforcing strict `default-src 'none'` CSP, pt-BR 2-decimal `tabular-nums`, standardized `#seasonal-credit-chart` bars, XSS-safe title validation, unit tests and `PYTHONUTF8=0` CLI subprocess checks (`tests/test_seasonal_credit.py`) plus `docs/integration.md`, leaving all 18 `docs/*.html` pages unchanged byte-for-byte.

- Add standalone printable HTML reports `economics_report_html`, `partial_budget_report_html`, `leasing_report_html`, and `planning_report_html` (`src/agrofinbr/reporting.py`, exported in `src/agrofinbr/__init__.py`) and add `--html`/`--title` flags to `agrofinbr economics`, `agrofinbr partial-budget`, `agrofinbr land-payments`, and `agrofinbr optimize-plan` (`src/agrofinbr/cli.py`). Add exact `Fraction` conversion via `_as_decimal` in `reporting.py` so certified linear plans with non-terminating rational results render cleanly in pt-BR 2-decimal `tabular-nums` format under strict `default-src 'none'` CSP, with keyboard-focusable `.scroll` regions, standardized `#chart-key`/`#chart-scale` signed bars, empty-offer / `infeasible_minimum` guards (no empty charts/tables), and XSS-safe title validation. Cover with unit, edge-case, XSS, and `PYTHONUTF8=0` CLI subprocess tests in `tests/test_economics.py`, `tests/test_leasing.py`, and `tests/test_planning.py` plus `docs/integration.md`, leaving all 18 `docs/*.html` pages unchanged byte-for-byte.

- Instrument R03 Conab quarantine root-cause diagnostics on `feature/conab-cost-reconciliation-r03` (`scripts/normalize_conab_costs.py`, `tests/test_conab_cost_normalization.py`): add non-sensitive enum classifiers `classify_reconciliation_mismatch` (magnitude bands, tolerance multiples, factor hints), `classify_productivity_pattern`, and `classify_header_rejection`, aggregate them in `summarize_review_diagnostics` (without exposing raw values or `"residual"`), and emit `NATIVE_TONNE_DIAGNOSTICS` alongside `COST_REVIEW_DIAGNOSTICS` while preserving all existing acceptance/review dispositions, tolerances, and `agrofinbr-conab-native-tonne-v1` compatibility. Also cleaned up the three already-merged branches (`audit/technical-functional-018`, `feature/conab-cost-review-018`, `feature/site-and-market-quality-018`) after integrating into `main`.

- Reconcile energy as a direct milk cost where the annual-to-unit ratio independently matches 365 days of reported daily output. Expose conditional diagnostics for ambiguous activity-column units in local reports.

- Diagnose dairy sheets where a common cost ratio leaves volume and allocation underdetermined. Reconcile transport and milking-material treatments separately and preserve source coordinates for abbreviated headers.

- Reconcile annual dairy activity costs and per-litre milk costs by line item in local Conab reports. Preserve period-specific enterprise evidence and quarantine inconsistent volumes.

- Inspect local Conab dairy estimates with cell-level annual activity and per-litre milk costs. Record the 12 state archives and close the pending mamona normalization audit.

- Align the pre-existing 50-kg diagnostic expectation with the intentionally more specific `sc50kg` classification introduced in `5f546e3`; add the observed R$/50 KG spelling to the rejection test, preserving all quarantine and no-cost assertions. Record the first failing CI and rerun the complete suites.

- Confirm all seven CI workflows for `247c5d8`; extend local Conab normalization to the verified 2008–2025 mamona archive (27 catalog-inspected worksheets), using only unambiguous explicit 60-kg and hectare costs. Keep 50-kg and ambiguous headers under review, add diagnostic unit classification, Python and shared browser portable-reference support, and a thirteenth real source job. No inferred market mapping, no published cost data; new CI pending.

- Confirm all seven CI workflows on `2aa4c61`, then extend local project integration to fixed-rate PRICE/SAC financing: `financing_dated_schedule_csv`, explicit `dated-financing` CLI and optional single-system dated export from Investments with calendar and disbursement selection. Share the dated schedule serializer with seasonal credit and fix context-dependent cent loss. Add five Python regression tests (including an independent annuity oracle), exact CSV parity and Chromium download/import/project regression; update CSP and continuity documents. New CI pending; no data or release changes.

- Continue the audit in PR #14 after confirming all CI checks for `cefef69`. Preserve cents in `scheduled_crop_cash_budget` under low caller Decimal precision, align monthly percentages in both crop cash APIs to the browser's six-place resolution, and show exact per-column totals/status in `safra.html` (updated CSP hash). Add three regression tests, a 250-case rational allocation oracle, boundary Python/JS parity, and Chromium invalid-to-valid schedule regression. Document evidence and limitations; new CI pending, no data or release changes.

- Audit the integrated main baseline `8505bce`, confirm Actions/Pages evidence, and add isolated numerical boundary fixes: zero-rate loan precision, absorbing total loss in compounded return, discount denominator near -100%, and exact cash-flow magnitude validation. Add six regression tests with independent rational checks and record scope/limits in `docs/auditoria-tecnica-2026-12-10.md`. New CI pending at documentation time; no source data, version or release changes.

- Fast-forward integrate PR #11 (`830d917`), PR #12 (`443a34a`), and PR #13 (`ba43f14`) into `main` with maintainer authorization (`4ea8371..ba43f14`), bringing the technical/data audit, Conab cost-reference parsing/comparison (`src/agrofinbr/cost_reference.py`), two-decimal visual standardization across all 18 `docs/*.html` pages and Python HTML reports, standalone printable reports and CLI `--html`/`--title` support through livestock feedlot/dairy, and permanent continuity documentation to `main` (triggering `main` CI workflows and GitHub Pages rebuild without altering `pyproject.toml` `0.17.0` or publishing to PyPI); sync `HANDOFF.md`, `PROJECT_STATE.md`, `ROADMAP.md`, and `CHANGELOG.md` post-merge.

- Add standalone printable HTML reports `feedlot_report_html` and `dairy_report_html` (`src/agrofinbr/reporting.py`, exported in `src/agrofinbr/__init__.py`) and add `--html`/`--title` flags to `agrofinbr feedlot` and `agrofinbr dairy` (`src/agrofinbr/cli.py`). Both enforce strict `default-src 'none'` CSP, pt-BR 2-decimal `tabular-nums` tables, keyboard-focusable `.scroll` regions, standardized `#chart-key`/`#chart-scale` signed bars (`#feedlot-chart` and `#dairy-chart`), explicit 15 kg carcass arroba / period-total disclaimers, `"Não aplicável"` zero-sales/zero-production handling, all-zero chart states, and XSS-safe title validation. Cover with unit and `PYTHONUTF8=0` CLI subprocess tests in `tests/test_livestock.py` plus `docs/integration.md`, leaving all 18 `docs/*.html` pages unchanged byte-for-byte.

- Add standalone printable HTML reports `investment_report_html` and `financing_report_html` (`src/agrofinbr/reporting.py`, exported in `src/agrofinbr/__init__.py`) and add `--html` (mutually exclusive with `--csv`) and `--title` flags to `agrofinbr investment` and `agrofinbr financing` (`src/agrofinbr/cli.py`). Both enforce strict `default-src 'none'` CSP, pt-BR 2-decimal `tabular-nums` tables, keyboard-focusable `.scroll` regions, standardized `#chart-key`/`#chart-scale` charts (`#investment-chart` and `#financing-chart`), clear `irr_status`/payback labels, zero-rate and all-zero chart states, and XSS-safe title validation. Cover with unit and `PYTHONUTF8=0` CLI subprocess tests in `tests/test_investment.py` plus `docs/integration.md`, leaving all 18 `docs/*.html` pages unchanged byte-for-byte.

- Add standalone printable HTML reports `liquidity_report_html` and `machinery_report_html` (`src/agrofinbr/reporting.py`, exported in `src/agrofinbr/__init__.py`) and add `--html`/`--title` flags to `agrofinbr liquidity` (mutually exclusive with `--csv`) and `agrofinbr machinery` (`src/agrofinbr/cli.py`). Both enforce strict `default-src 'none'` CSP, pt-BR 2-decimal `tabular-nums` tables, keyboard-focusable `.scroll` regions, standardized `#chart-key`/`#chart-scale` charts (`#liquidity-chart` dual/single mode and `#machinery-chart`), over-capacity warning callout, `"Não aplicável"` undefined handling, all-zero chart states, and XSS-safe title validation. Cover with unit and `PYTHONUTF8=0` CLI subprocess tests in `tests/test_cashflow.py` and `tests/test_machinery.py`, plus `docs/integration.md`, leaving all 18 `docs/*.html` pages unchanged byte-for-byte.

- Add standalone printable HTML reports `risk_report_html` and `crop_season_report_html` (`src/agrofinbr/reporting.py`, exported in `src/agrofinbr/__init__.py`) and add `--html`/`--title` flags to `agrofinbr risk` and `agrofinbr crop-season` (`src/agrofinbr/cli.py`). Both enforce strict `default-src 'none'` CSP, pt-BR 2-decimal `tabular-nums` tables, keyboard-focusable `.scroll` regions, standardized `#chart-key`/`#chart-scale` signed bars (`#risk-chart` / `#crop-chart`), `"Não aplicável"` undefined handling, all-zero chart states, and XSS-safe title validation. Cover with unit and `PYTHONUTF8=0` CLI subprocess tests in `tests/test_risk.py` and `tests/test_crop.py`, plus `docs/integration.md`, leaving all 18 `docs/*.html` pages unchanged byte-for-byte.

- Add standalone printable HTML reports `whole_farm_report_html` and `financial_diagnosis_report_html` (`src/agrofinbr/reporting.py`, exported in `src/agrofinbr/__init__.py`) and add `--html`/`--title` flags to `agrofinbr whole-farm` and `agrofinbr financial-diagnosis` (`src/agrofinbr/cli.py`), extracting shared `_signed_bar_rows_and_scale` helper with `hedge_report_html`. Both reports enforce strict `default-src 'none'` CSP, pt-BR 2-decimal `tabular-nums` tables, keyboard-focusable `.scroll` regions, explicit handling of undefined margins/ratios and all-zero charts, and XSS-safe title validation. Cover with unit and `PYTHONUTF8=0` CLI subprocess tests in `tests/test_wholefarm.py`, `tests/test_diagnosis.py`, and `tests/test_farm_io.py`, plus `docs/integration.md`, leaving all 18 `docs/*.html` pages unchanged byte-for-byte.

- Add standalone printable HTML report `market_profile_html` (`src/agrofinbr/reporting.py`, exported in `src/agrofinbr/__init__.py`) and CLI subcommands `agrofinbr market-profile` and `agrofinbr market-correlation` (`src/agrofinbr/cli.py`), exposing `historical_price_profiles` and `market_return_correlation` with `--days`, `--as-of`, `--html` and validated `--title` (extracting shared `_validate_report_title` helper in `reporting.py`). Cover HTML/empty-state/XSS/validation and `PYTHONUTF8=0` CLI subprocesses in `tests/test_price_profile.py` and `tests/test_market_correlation.py`, document in `docs/integration.md`, and leave all 18 static `docs/*.html` pages unchanged byte-for-byte.

- Add standalone printable HTML report `hedge_report_html` (`src/agrofinbr/reporting.py`, exported in `src/agrofinbr/__init__.py`) and CLI subcommand `agrofinbr hedge` (`src/agrofinbr/cli.py`) supporting `BGI`/`CCM`, `sell`/`buy`, JSON output, `--html` and validated `--title`. The HTML report uses strict CSP `default-src 'none'`, pt-BR 2-decimal formatting with `tabular-nums`, standardized `#chart-key`/`#chart-scale`/`#hedge-chart` signed bars, over-hedge warning callout, zero-state handling, and explicit cash-stress disclaimers. Cover with unit, zero/XSS/validation, and Windows `PYTHONUTF8=0` CLI subprocess tests (`tests/test_hedge.py`) plus `docs/integration.md`, leaving all 18 `docs/*.html` pages unchanged byte-for-byte.

- Fix the two Cycle 12 regressions identified on `27fbfa0` in CI: add `src/` to `sys.path` in `tests/test_validation_runner_reliability.py` so `inspect_deral_history` imports `agrofinbr` cleanly when invoked without `PYTHONPATH=src` in `normalize-conab-costs.yml`, and add `return n;` to the `tag(...)` helper inside `simpleChart` in `docs/mercado.html` (recalculating its CSP SHA-256 digest while preserving `build_market_offline.template_contract`) so `<circle><title>` tooltip attachment executes cleanly without `TypeError`.

- Harden historical DERAL/IPCA CI inspection (`scripts/inspect_deral_history.py`): add bounded transient transport retries (max 3 attempts with 1s/2s backoff for selected transient network/gateway errors, never retrying 403/404/429, `Retry-After`, off-host redirects, or invalid payloads) via `fetch_deral_bytes` and `fetch_ipca_with_retry`, add single fresh-profile Chromium timeout retry via `render_local_viewer`, and add synthetic failure-path coverage in `tests/test_validation_runner_reliability.py`. Apply targeted visual/accessibility polish on four HTML pages with recalculated CSP SHA-256 digests (`docs/mercado.html` `<title>` point tooltips in `simpleChart`, `docs/hedge.html` right-aligned `tabular-nums` table columns and row hover, `docs/investimentos.html` and `docs/comparar.html` keyboard-focusable `.scroll` regions with `tabIndex=0`/`role="region"`), preserving `build_market_offline.template_contract` and `docs/comparar.html` pre-DOM parity.

- Standardize all visual numeric displays to two decimal places across the site and Python HTML reports without altering internal calculation precision, CSV/JSON exports, source provenance, or cross-page reference transfers (`#ref=` / `yield.value`): round market metrics, historical price profile, seasonal indices, cattle cycle indicators, Pearson correlation, and Conab crop progress (`docs/mercado.html`), comparative ratios (`docs/comparar.html`), decision ratios (`docs/decisoes.html`), linear plan metrics (`docs/planejamento.html`), crop and Conab transfer cards (`docs/safra.html`, `docs/liquidez.html`), and `_number` in Python reports (`src/agrofinbr/reporting.py`, adding pt-BR thousands grouping and `-0,00` guards). Polish data presentation across all 18 HTML pages and printable reports (`tabular-nums`, right-aligned numeric columns and `"01 · Jan"`..`"12 · Dez"` month labels in `docs/mercado.html`, semantic `+`/`-` tone styling on signed variations, flex-aligned `.metric` cards, zebra striping in `tbody`, and elimination of X-axis label collision in `simpleChart`), recalculating CSP SHA-256 digests (`build_market_offline.template_contract`, `comparar.html` pre-DOM sync, and Conab shared block verified), and add a permanent `<= 2` display-decimals regression guard in `tests/test_data_and_site_integrity.py`.

- Add local Conab cost-reference parsing, cohort filtering, portable single-reference roundtrip, compatible municipal monthly producer-price matching and comparison (`src/agrofinbr/cost_reference.py`), and printable standalone HTML comparison reporting `cost_comparison_html` (`src/agrofinbr/reporting.py`, avoiding empty charts/tables and preserving CSP `default-src 'none'`). Export all public APIs in `agrofinbr`, add CLI subcommands `cost-references` (filters and `--export-sheet`) and `cost-compare` (candidate listing without spreads by default; confirmed spreads, `--area-ha` scenario, `--csv`, and `--html` via explicit `--confirm-commercial-compatibility`), extend Python/JavaScript parity in `tests/test_browser_economics.cjs` and `scripts/check_economics_parity.py`, document in `docs/integration.md`, and cover with synthetic unit/CLI/oracle tests (`tests/test_cost_reference.py`, `tests/test_math_oracles.py`). Preserve all 18 static HTML pages and their CSP digests byte-for-byte.

- Standardize layout, navigation, accessibility, and metadata across all 18 static HTML pages in `docs/*.html` without altering any inline `<script>` or CSP SHA-256 digest: switch `.quick` shortcuts in `docs/painel.html` to a responsive 4-column `auto-fit` grid (eliminating the orphan card on row 2), convert `docs/index.html` `<nav>` to clean flexbox and remove stray `·` separators between `<nav>` links across 6 pages, unify `:focus-visible` to high-contrast `#236b45` with `.scroll:focus-visible` across all pages, add `tabindex="0" role="region" aria-label="..."` to all horizontal `.scroll` tables (14 pages), add `scope="col"` to all `<thead>` headers (73 headers across 6 pages), add `<meta name="description">` (11 pages) and `<noscript>` fallbacks (5 pages), and lock all checks permanently in `tests/test_data_and_site_integrity.py`.

- Isolate `Decimal` accumulation under `localcontext(prec=40)` in `rural_credit_year` (`src/agrofinbr/credit.py`), guard against signed-zero `"-0,00"` formatting in `regional._display` (`src/agrofinbr/regional.py`) and `scenarios._display` (`src/agrofinbr/scenarios.py`), route all CLI HTML/CSV/JSON stdout writes through `_write_utf8` (`src/agrofinbr/cli.py`) to prevent Windows CP1252 UTF-8 corruption and `\r\r\n` doubling, and add subprocess `PYTHONUTF8=0` + full 17-module `prec=6` invariance tests (`tests/test_cli.py`, `tests/test_math_oracles.py`).

- Standardize negative BRL formatting (`-R$ ...`, normalized `-0` -> `R$ 0,00`) and `-0,0000` handling in `src/agrofinbr/reporting.py`, add standalone printable HTML report `integrated_crop_plan_html` (exported in `agrofinbr`, with strict `default-src 'none'` CSP and standardized `#chart-key`/`#chart-scale` 12-month liquidity chart) plus `--html` option on `agrofinbr integrated-crop-plan` (`src/agrofinbr/cli.py`), document in `docs/integration.md`, and cover with unit/CLI/Chrome checks (`tests/test_integrated_crop_credit.py`).

- Fix the `b3d4243` P0 assertion in `tests/test_browser_crop.cjs` (largest remainder `0.35` on `1000.01 × 35%` assigns the extra cent to month 1: `[35001n, 25000n, 20000n, 20000n]`) and close the remaining core Python/JavaScript parity gap (`R10`) by adding `scripts/check_core_parity.py` (comparing `docs/index.html`, `docs/pecuaria.html`, and `docs/investimentos.html` against Python `stress_test`, `feedlot_budget`, `dairy_budget`, `evaluate_investment`, and `financing_schedule` across 263 fields), emitting the matching JSON references in `test_browser_demo.cjs`/`test_browser_livestock.cjs`/`test_browser_investment.cjs`, wiring `check_core_parity.py` into `.github/workflows/browser-demo.yml`, and adding negative/mapping unit coverage in `tests/test_math_oracles.py`.

- Expose `scheduled-crop-cash` and `integrated-crop-plan` CLI subcommands (`src/agrofinbr/cli.py`), add explicit month-by-month percentage scheduling (`Parcelado por mês (% explícito, 1 a 12)` via exact `BigInt` largest-remainder allocation) alongside simple scheduling in `docs/safra.html` (CSP SHA-256 recalculated), extend `tests/test_integrated_crop_credit.py`, `tests/test_browser_crop.cjs`, `scripts/check_crop_parity.py`, and `tests/test_browser_csv_integration.cjs`, and update `docs/integration.md` (R07).

- Conduct full data, calculation and presentation audit (`docs/auditoria-dados-e-qualidade-2026-12-09.md`): enforce LF bytes on the 31 `docs/market-data/*.json` archives via `.gitattributes` so `data_sha256` hashes verify identically across Windows and Linux; standardize negative BRL formatting (`-R$ ...` / `−R$ ...`) in `docs/comparar.html` and `docs/continuidade.html`; omit undefined `"—"` metric cards in `docs/safra.html`, `docs/pecuaria.html` and `docs/decisoes.html`; clarify single-observation chart caveats in `docs/mercado.html` (recalculating CSP SHA-256 digests and keeping `comparar.html` pre-DOM sync and `build_market_offline.py` contract valid); and add `tests/test_data_and_site_integrity.py`.

- Add `scheduled_crop_cash_budget`, `IntegratedCropCreditPlan`, and `integrated_crop_credit_plan` (`src/agrofinbr/integration.py`, exported in `agrofinbr`) to connect crop-season economics and optional seasonal credit to 12-month liquidity using explicit monthly percentage schedules, exact rational cent allocation, separate tracking of deferred revenue, excluded COE and noncash COT/CT additions, and fixed contractual debt across stress (`tests/test_integrated_crop_credit.py`, `examples/integrated_crop_credit.py`, `docs/integration.md`).

- Harden core `Decimal` precision (`localcontext(prec=40)`) in `farm_budget`, `productivity`, `compound_return` (excess-return accumulation avoiding `(1 + g) - 1` cancellation and rejecting `str`/`bytes`), `feedlot_budget`, `dairy_budget`, and `stress_test`. Guard `parse_debt_schedule` against bare CR, NUL bytes, and lone UTF-16 surrogates, add visual bar/zero legend samples and common scale text (`-R$ ... a R$ ...`, zero state) to `scenario_html`, and add independent rational/algebraic oracle tests (`tests/test_math_oracles.py`).

- Fix the pt-BR currency bound parser in `tests/test_browser_csv_integration.cjs` (`assertBarGeometry`, R08) to extract and compare signed BRL limits (`-R$ ...`) instead of plain numbers, keeping all page calculations and tolerance bounds intact. Fix Windows CRLF/UTF-8 output for CLI budget CSV commands (`src/agrofinbr/cli.py`) and add a subprocess CRLF/BOM regression test (`tests/test_budget_io.py`).

- Consolidate the permanent continuity system already introduced in the stacked development PRs: link all seven documents from README, extend the checkout-only documentation guard, add a PR continuity checklist, and refresh the verified branch/CI state and next reproduction step. Record the latest Chromium bar-scale regression without claiming a fix or changing calculation/data/release behavior.

- Restore the nonmatching cost-reference filter explicitly after the synthetic pagination scenario and require confirmation of the original two-row file before export checks. Add shared monetary scale, visual legends, sign/direction and invalid or stale chart handling to the budget, investment, cash and machinery bars; omit undefined budget metrics with an explanation. Test bar geometry against rendered values and zero/stale states in Chromium; preserve model code and data.

- Confirm offline viewer repair with 300 unit tests, installed distribution, real DERAL/IPCA and synthetic Chromium output on a6dc2ea. Improve charts: distinguish comparable cost layers using actual shapes as well as color, expose every original point and cell in a bounded 50-row table, hide undefined cost cards with explanation, add matching market stroke legends and descriptions without changing market scripts, and hide stale risk panels until a valid simulation with an explicit shared scale. Add browser regression cases; preserve all original observations and models.

- Fix offline market viewer regression from the additional accessibility script: validate the original CSP and script digests, permit only the reviewed helper, preserve it byte-for-byte, replace only model data, regenerate its hash and enforce connect-src 'none'. Add negative template tests and an end-to-end generated synthetic offline page in the browser suite. Record approved ANP aggregate validation (77,467 observations, 132 series, 66 partitions, 33 geographies) and unchanged Conab baseline; no redistribution.

- Confirm 1,086 locally accepted Conab references across 12 unchanged workbooks and all checks on 443a34a. Add a keyboard-first skip link in every published HTML page, preserving original model scripts and four product/quote fragments; extend static and real-browser checks. Add ANP aggregate local partition inventory, bounded Python serialization roundtrip, hashes and browser parser validation of all partition observations; no public data redistribution.

- Diagnose actual source transport and browser-process failures from the prior HEAD. Add bounded retries for transient Conab transport errors (not denied/rate-limited requests or invalid payloads), one retry for Chromium process timeout only with a fresh profile and explicit diagnostics, and synthetic failure-path tests. Expand initial real-browser keyboard traversal, reverse Tab and body contrast from five pages to every published page, with inventory consistency. Confirm partial real-source improvement (+84 accepted across ten successful workbooks); two downloads and the PR browser run require revalidation.

- Recognize explicitly labelled productivity quantities in a separate text cell, distinguishing productivity parsing errors from nonnumeric monetary cells. Add opt-in local native BRL/t sidecar with original values, cells, source hash, strict native reconciliation and independent exact rational validation in CI; do not mix tonne records into the existing sack/browser report. Confirm previous 985/723 baseline and aggregate 736 reconciliation occurrences; new real-source results pending.

- Validate all 12 Conab workbooks after the first historical-label revision: unchanged source hashes, 985 accepted local records and 723 reviews. Restrict 60 kg cost headers to verified forms (reject ambiguous suffixes such as 160 kg), inspect all independently readable cost layers and both units before quarantining, and log aggregate diagnostic counts without exposing cell values. Preserve original primary reason ordering and local-only detailed reports; no acceptance of tonne or unspecified sack units.

- Review the historical Conab normalization failures across all 12 workbooks. Recognize explicitly spelled-out harvest ordinals and effective-cost report headings observed in source layouts, retain report type in possible duplicate identities, and attach local-only worksheet cell diagnostics for cost-band ambiguity, nonnumeric values, missing layers and reconciliation errors. Preserve cost acceptance tolerance, original values, quarantine, and no redistribution; new source-run results pending.

- Introduce repository-owned continuity documentation: agent rules, current architecture, prioritized roadmap, handoff, test evidence and source register; add a checkout-only documentation integrity test to existing unittest discovery and link the system from README. No change to calculations, datasets or package version.

- Add independent static inventory checks for every published page, local navigation and anchor resolution, script syntax, content-security-policy hashes, duplicate IDs and explicit labels. Cover the activity directory in initial Chromium rendering, synchronize all market catalog anchors and broaden browser CI triggers to all package modules, scripts and tests.

- Bound JSON numeric tokens across supported Python versions, reject floating overflow/underflow and sanitize malformed HTTP responses; reject malformed SIDRA value/unit types rather than reporting them as missing data. Evaluate Fisher real returns via an algebraically stable expression and cross-check against exact rational growth factors; verify PRICE payments against an independent discounted-flow sum.

- Audit archive integrity: pin SHA-256 of the 31 normalized CEPEA JSON files in the reviewed index, validate all response bytes before parsing, bound streamed responses and requests, and test rejection of an altered interior observation and an oversized response. Original published observations remain unchanged.

- Integrate historical price profiles, exact-period return correlations, regional Conab cost reference exploration and local selected-reference transfer to Safra and Liquidez (PRs #7 and #8). Preserve original data and explicit confirmation; no public redistribution of cost workbooks.
- Standardize adaptive chart scales across market, hedge and cost pages (PR #9), with unique pt-BR tick labels and at most two decimal places, keeping original observations and computations. Validated 10,011 ranges and 417 series; 18 pages at five viewport widths.
- Require B3 source and futures settlement kind together in Python and browser imports. Serialize local price/IPCA imports and preserve the prior IPCA on rejected input. Revalidate current reference fragments and the reviewed target before applying prices across calculators. Preserve the nominal as-of date in real-price summaries. Regression checks cover synthetic inputs only; combined CI required before integration.

## 0.17.0 (prepared for manual publication)

- Preserve 550 official bulletin observations and add 9,702 attributed noncommercial CONAB-derived observations from 15 reviewed intermediary CSV files, totaling 222 separately identified series. Keep material discrepancies and questionable units quarantined.
- Add exact-date physical trade ratios and 118 national IBGE cattle slaughter quarters with weighted rolling female share, annual comparisons and explicit limitations.
- Add dated national crop planting/harvest progress, 388 official IPCA index months directly in the public viewer, and explicit confirmed transfer of compatible nominal references to local calculators.
- Expand the local DERAL producer-price workbook converter to all 37 monthly worksheets in the reviewed source, 38 separate series and 12,345 positive numeric observations, retaining the documented potato unit break. No public DERAL redistribution.
- Add read-only weekly source review, archive change detection, validation tests and proposed producer pilot. Complete CONAB exports, authorized B3 delivery and external pilot remain pending.

## 0.16.0 (development snapshot)

- Expand the public noncommercial Conab historical snapshot to 550 observations across 19 separate series from 30 validated weekly bulletins; keep original overlapping values, explicit gaps, per-report attribution, and a source link for each built-in series' latest observation. Add local DERAL/IPCA viewer and dated market context; no live B3 feed or automatic market-data publication.

- Reorganize dashboard around individual activities and custom farm projects; add product-specific navigation, selected V2 components and empty-budget warnings with browser checks.

- Add normalized market CSV, DERAL local workbook conversion, explicit SIDRA IPCA acquisition, exact B3 ticker/unit checks, same-day maturity comparison, local incremental imports, seasonality, real-price display and long-history pagination. No automated B3 public-hub collection or bulk market redistribution.

- Add dated market dashboard with source/unit/market/frequency separation, historical observations, range statistics, missing/stale labels and product-specific cycle notes; explicit optional local noncommercial CEPEA acquisition and parity tests. No live public feed or automatic cycle forecast.

- Add BRL BGI/CCM hedge sizing from conservative open exposure, seller/buyer alternatives, terminal future and purchased option scenarios, price/result curves, conditional premium limits, basis, overhedge and cash stress checks; educational guides and browser parity tests.

- Add a local browser study comparison, confirmed JSON imports/exports, baseline selection, printable summary and shared-model synchronization with Python parity tests.
- Prioritize core cost, cash and credit tasks in navigation, with a proposed voluntary pilot and structured public feedback template. No external adoption or professional validation claimed.

- Complete browser export of confirmed risk and settlement assumptions for local studies; test download and Python file acceptance.
- Make scenario opening balances, reserves and shocks explicit; omit non-comparable shortfall deltas and report net cash flow differences excluding opening balances.
- Document market evidence, core priorities and proposed user validation without claiming adoption or professional endorsement.

- Add bounded versioned multi-case studies, preserving V1/V2 cash projects and optional module assumptions; compare aligned periods against an explicit baseline and produce local producer/analyst reports.
- Add CLI study packing, fictional template, exact comparison, missing-value and resource-limit regression tests.

- Add local browser calculators for joint activity risk and illustrative patrimonial continuity, exact-cent BigInt arithmetic, seeded parity, accessible controls and printable individual scenarios.

- Add multi-activity operating-result risk with explicit shared ranks, common costs deducted once, reproducibility and analytic reference cases.
- Add illustrative patrimonial settlement liquidity, exact-cent allocations and explicit debt, expense and reserve assumptions.
- Add static local printable project HTML export and optional risk/continuity sections in the Python API, with escaping and reference tests.
- Add a manually certified three-resource optimization reference; external professional validation remains outstanding.

- Add local decision calculator interface and dated debt preview/confirmation workflow with cross-language and Chromium tests.
- Compare farm production value ratios directly to the selected IBGE reference, preserving source, year, unit and missing values.
- Document reproducible independent review tasks and remaining validation limits.

## 0.15.0 (published 2026-12-08)
- Add complete dated seasonal debt schedule export and idempotent multi-period credit replacement with explicit later payments.
- Add illustrative yield insurance, terminal price protection, feed mass/cost budget and comparable regional metrics with documented assumptions and regression tests.

- Add exact-cent crop cash components, seasonal debt/funding components with explicit disbursement choice and later-payment disclosure, and strict idempotent column-group replacement.
- Add CLI CSV composition commands and integration tests.
- Add bounded versioned multi-period cash projects, exact component aggregation, consolidated credit-oriented reports, nominal period comparison and local CONAB survey CSV adapter following agrobr's documented schema.
- Add project workspace with explicit component editing/import, local save/reopen, printable report, consolidated CSV, exact browser/Python parity and responsive integration checks.
- Add empty-project creation, printed component breakdown, non-blocking possible duplicate warnings and a ready-to-use voluntary validation worksheet.
- Expand deterministic cross-language parity to varied multi-component budgets, both project schema versions, and extreme monetary values.
- Improve draft safety, exact large-value monetary formatting, strict browser decimal validation and first-deficit timing in project reports.
- Add backward-compatible V2 project records with explicit known/unknown post-horizon debt-service metadata; keep future payments outside the twelve-month budget.
- Add an explicit optional agrobr CONAB survey query and compatible CSV output; validate its documented interface with synthetic tests, without installing agrobr by default.
- Connect crop and seasonal loan tools to cashflow with explicit local CSV exports, selective replacement preview/confirmation and end-to-end browser reconciliation.


## 0.14.0 (published 2026-12-08)

- Add finishing gain cost denominators, detailed dairy COE/COT/CT, contractor quote conversion and seasonal repayment schedule with fixed annual effective rate.
- Add a privacy-preserving proposed user validation protocol and numerical regression tests.
- Add responsive small-viewport checks, labelled-control checks and internal-link validation in Chromium.
- Add guided practical/advanced navigation, detailed dairy and finishing metrics, seasonal loan CSV, hectare quote conversion and balance interpretation, with browser interaction and cross-language checks.


## 0.13.0 (published 2026-12-08)

- Add practical crop-season budgets per hectare and marketed unit, layered economic costs, break-even thresholds and fixed-hectare cost stress analysis.
- Document task-oriented usability review and outstanding user validation.
- Clarify cash shortfall timing and amount, simulated downside frequencies, livestock cost denominators and investment concepts; invalidate stale outputs/exports in cashflow, risk and financing forms.
- Add guided local crop browser calculator with independent quick/detailed cost modes, explicit units, exact rational comparisons, Portuguese decimal input, practical dashboard navigation, parity and Chromium interaction tests.


## 0.12.0 (published 2026-12-08)

- Add exact continuous farm resource allocation for bounded small linear programs, primal/dual certificates and explicit minimum-plan shortfalls.
- Add economic land-use payment comparison, target residual and break-even yields.
- Add local CLI input, independent geometric optimization tests and documented limits.
- Add browser planning for two continuous activities and three resources using exact rational vertex enumeration; compare 100 deterministic problems with Python simplex, compare land-payment reference indicators, and exercise local export and validation in Chromium.

## 0.11.0 (published 2026-12-08)

- Add whole-farm enterprise consolidation, internal transfer elimination and exact cent allocation of common costs.
- Add balance-sheet, liquidity, solvency and income-based return metrics with explicit denominator handling.
- Add strict bounded local JSON input, CLI, fictional examples and regression tests.
- Add machinery field capacity and annual economic ownership/custom-hire comparison with crossing and capacity checks, browser calculator, parity and real-browser interaction tests.
- Add local whole-farm and financial diagnosis browser editor, exact BigInt cent allocation, JSON input export, and numerical parity tests.

## 0.10.0 (published 2026-12-08)

- Add COE/COT/CT economic cost layers, margins and per-unit costs.
- Add straight-line depreciation, own-capital opportunity cost and partial budgets.
- Add documented assumptions, CLI, synthetic examples and reconciliation tests.
- Add local economic-cost browser calculator, Python/JavaScript reference parity and Chromium initial-render and interaction checks.

## 0.9.0 (development)

- Add typed annual regional IBGE benchmarks for soybean, corn, cattle and milk.
- Validate dimensions, source units, missing values and geographic codes; expose raw observations, query provenance and derived economic indicators.
- Add regional CLI, documentation and mocked/live source checks.
- Add local regional CSV and script-free HTML reports with provenance, source-text escaping and regression tests.
- Add integrated browser dashboard, fixed official regional examples, validated local JSON import and descriptive crop yield comparison, with real-browser interaction checks using synthetic Python CLI output.

## 0.8.0 (published 2026-12-08)

- Add bounded local CSV import and template export for seasonal cash budgets.
- Support Brazilian and dot-decimal formats with exact fixed-schema and numeric validation.
- Add CLI budget-template and liquidity analysis with JSON/CSV reports.
- Add privacy-preserving validation errors and regression tests.
- Add local browser file selection, explicit import, template and edited budget exports, without uploading values.
- Add isolated Chromium regression test for valid/invalid file import and actual local download.

## 0.7.0 (development)

- Add reproducible bounded Monte Carlo operating-budget risk, explicit rank coupling, quantiles, downside frequency and paired project comparison.
- Add analytical, boundary and reproducibility tests, transparent methodology, CLI and example.
- Add browser comparison, downloadable CSV of inputs and summaries, and CSP/analytical JavaScript checks.
- Add explicit numerical Python/JavaScript risk parity and actual Chromium initial-render smoke checks.
- Document comparison and quality roadmap without unsupported superiority claims.

## 0.6.0 (development)

- Add twelve-month cash liquidity and simplified debt-service coverage, excluding new financing from coverage.
- Add explicit reserve shortfalls, required opening cash, deterministic revenue and operating-cost stress, examples and tests.
- Add offline browser simulator, CSV exports and numerical parity/CSP checks.

## 0.5.1 (development)

- Restrict Python network requests to documented HTTPS BCB and IBGE data endpoints; reject redirects, malformed and oversized responses, and excessive query ranges.
- Add sanitized error messages, regression tests, credential/output ignore rules and a privacy notice.
- Pin CI actions, disable checkout credential persistence and inspect distribution contents before publication, and enforce browser CSP with per-script hashes.
- Export investment cash flows and financing schedules as local CSV files in Python, CLI and browser tools.

## 0.5.0 (development)

- Add periodic cash-flow appraisal, NPV, conventional IRR and payback.
- Add same-horizon project comparison, PRICE and SAC amortization schedules.
- Add CLI commands, reproducible financial examples, documented limitations and numerical tests.

## 0.4.0 (development)

- Add deterministic cattle finishing lot and dairy period budgets, with explicit units and assumptions.
- Add livestock command-line reports, reproducible examples, methodology and unit tests.

## 0.3.0

- Add deterministic farm-budget sensitivity analysis with custom scenarios.
- Add self-contained accessible HTML report and CLI export.
- Add scenario tests, examples, methodology and distribution documentation.

## 0.2.0

- Add source-documented BCB rural credit originations and portfolio balance for individuals.
- Add complete-year report and CSV export with explicit units.
- Add offline tests of monthly validation and aggregation, plus separate live API checks.
- Fix Python 3.10 SIDRA test mocking.

## 0.1.0 (initial development version)

- Banco Central SGS client with bounded date windows.
- Generic IBGE SIDRA client with explicit source units and missing values.
- Deterministic farm budget, loan, real return and productivity calculations.
- Command-line JSON output, examples and offline unit tests.
