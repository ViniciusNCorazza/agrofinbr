"""Command line with machine-readable JSON output."""
import argparse
from dataclasses import asdict
import json
import sys
from .decision import FeedIngredient, feed_budget, price_protection, yield_insurance
from .hedge import hedge_scenario
from .debt_schedule import financing_dated_schedule_csv
from .reporting import (
    project_report_html,
    integrated_crop_plan_html,
    cost_comparison_html,
    hedge_report_html,
    market_profile_html,
    whole_farm_report_html,
    financial_diagnosis_report_html,
    risk_report_html,
    crop_season_report_html,
    liquidity_report_html,
    machinery_report_html,
    investment_report_html,
    financing_report_html,
    feedlot_report_html,
    dairy_report_html,
    economics_report_html,
    partial_budget_report_html,
    leasing_report_html,
    planning_report_html,
    seasonal_credit_report_html,
    insurance_report_html,
    feed_budget_report_html,
    price_protection_report_html,
    reconciliation_report_html,
    rural_credit_report_html,
)
from .cost_reference import (
    compare_costs_to_market,
    cost_comparison_csv,
    filter_cost_references,
    match_cost_prices,
    portable_cost_reference_json,
    read_cost_report,
    reference_cost_scenario,
)
from .market import CEPEA_PRODUCTS, fetch_cepea_market, market_json, read_market, summarize_market
from .market_history import normalized_market_csv, read_deral_history, download_ipca, download_deral
from .market_intelligence import trade_ratio, market_return_correlation
from .price_profile import historical_price_profiles
from .budget_io import FIELDS as CASH_FIELDS
from .cashflow import CashMonth
from .credit import MAX_CREDIT_CSV_BYTES, read_credit_window, rural_credit_window
from .reconciliation import exposure_csv, parse_reconciliation
from .project import MAX_PROJECT_BYTES, _local_text, apply_activity, activity_impacts
from .study import study_template, study_json, pack_study, analyze_study, read_study, study_report_html
from . import sgs, sidra, farm_budget, loan_payment, DataSourceError, rural_credit_year, rural_credit_crop_year, credit_csv, stress_test, scenario_html, feedlot_budget, dairy_budget, evaluate_investment, financing_schedule, investment_csv, financing_csv, Triangular, RiskAssumptions, simulate_risk, read_budget_csv, budget_template_csv, liquidity_stress, liquidity_csv, regional_benchmark, REGIONAL_PRODUCTS, regional_csv, regional_html, economic_budget, partial_budget, straight_line_depreciation, capital_opportunity_cost, read_whole_farm, read_financial_diagnosis, field_capacity, compare_machinery, LandPayment, compare_land_payments, read_farm_plan, crop_season, seasonal_credit, budget_csv, crop_cash_budget, credit_cash_budget, replace_budget_columns, analyze_project, read_project, project_budget, read_agrobr_conab_csv, fetch_agrobr_conab, conab_reference_csv, seasonal_schedule_csv, apply_debt_schedule, read_debt_schedule, project_json, scheduled_crop_cash_budget, integrated_crop_credit_plan


def _parse_month_shares(entries, label: str) -> dict[int, str]:
    if not entries:
        raise ValueError(f"Provide at least one {label} entry as MONTH:PCT.")
    shares: dict[int, str] = {}
    for item in entries:
        if ":" not in item:
            raise ValueError(f"Invalid {label} entry {item!r}; use MONTH:PCT.")
        month_raw, pct_raw = item.split(":", 1)
        month_token = month_raw.strip()
        if not (month_token.isascii() and month_token.isdigit()):
            raise ValueError(f"Month must be an integer from 1 to 12 in {label}.")
        month = int(month_token)
        if not 1 <= month <= 12:
            raise ValueError(f"Month must be an integer from 1 to 12 in {label}.")
        if month in shares:
            raise ValueError(f"Duplicate month {month} in {label}.")
        pct = pct_raw.strip()
        if not pct:
            raise ValueError(f"Missing percentage in {label} for month {month}.")
        shares[month] = pct
    return shares


def _parse_ingredient(spec: str) -> FeedIngredient:
    parts = [p.strip() for p in spec.split(":")]
    if len(parts) not in (4, 5) or any(not p for p in parts):
        raise ValueError("Use CONSUMED:DM_PCT:CP_PCT:PRICE[:LOSS_PCT] for --ingredient.")
    return FeedIngredient(
        parts[0],
        parts[1],
        parts[2],
        parts[3],
        parts[4] if len(parts) == 5 else "0",
    )


def _write_utf8(text: str) -> None:
    """Write exact UTF-8 bytes without Windows text-mode CRLF doubling."""
    if hasattr(sys.stdout, "buffer"):
        sys.stdout.flush()
        sys.stdout.buffer.write(text.encode("utf-8"))
        sys.stdout.buffer.flush()
    else:
        sys.stdout.write(text)


def main(argv=None):
    parser = argparse.ArgumentParser(prog="agrofinbr")
    sub = parser.add_subparsers(dest="command", required=True)
    bcb = sub.add_parser("sgs", help="Banco Central time series")
    for x in ("series", "start", "end"):
        bcb.add_argument(x)
    ibge = sub.add_parser("sidra", help="IBGE API path")
    ibge.add_argument("path")
    farm = sub.add_parser("budget", help="Single-product farm budget")
    for x in ("quantity", "price", "variable_cost_per_unit", "fixed_cost"):
        farm.add_argument(x)
    loan = sub.add_parser("loan", help="Fixed-payment amortization")
    loan.add_argument("principal")
    loan.add_argument("monthly_rate_pct")
    loan.add_argument("months", type=int)
    credit = sub.add_parser("credit-year", help="Twelve months of directed rural credit to individuals (BCB)")
    credit.add_argument("year", type=int, help="Calendar or ending year, or July year with --crop-year")
    period = credit.add_mutually_exclusive_group()
    period.add_argument("--crop-year", action="store_true", help="Report July through June with the June balance")
    period.add_argument("--end-month", type=int, metavar="MONTH",
                        help="Report 12 months ending in this month (1-12) of YEAR")
    credit.add_argument("--from-csv", metavar="PATH",
                        help="Use a local dashboard or credit CSV without network (requires --end-month)")
    credit_fmt = credit.add_mutually_exclusive_group()
    credit_fmt.add_argument("--csv", action="store_true", help="Write monthly observations as CSV")
    credit_fmt.add_argument("--html", action="store_true", help="Write a standalone printable HTML report")
    credit.add_argument("--title", help="Optional report title (requires --html)")
    stress = sub.add_parser("stress", help="Illustrative farm budget stress scenarios")
    for x in ("quantity", "price", "variable_cost_per_unit", "fixed_cost"):
        stress.add_argument(x)
    stress.add_argument("--html", action="store_true", help="Write a self-contained HTML report")
    beef = sub.add_parser("feedlot", help="Single-cycle cattle finishing budget")
    for x in ("heads_placed", "heads_sold", "days"):
        beef.add_argument(x, type=int)
    for x in ("initial_weight_kg", "daily_gain_kg", "carcass_yield_pct",
              "purchase_price_per_head", "feed_cost_per_head_day",
              "other_cost_per_head_day", "other_lot_cost", "sale_price_per_arroba"):
        beef.add_argument(x)
    beef.add_argument("--sale-deduction-pct", default="0")
    beef.add_argument("--animal-days", type=int)
    beef.add_argument("--html", action="store_true", help="Write a standalone printable local HTML report")
    beef.add_argument("--title", help="Optional report title (requires --html)")
    dairy = sub.add_parser("dairy", help="Milk production and period budget")
    dairy.add_argument("days", type=int)
    for x in ("average_lactating_cows", "liters_produced", "liters_sold",
              "milk_price_per_liter", "feed_cost", "other_cost", "fixed_cost"):
        dairy.add_argument(x)
    dairy.add_argument("--other-revenue", default="0")
    dairy.add_argument("--html", action="store_true", help="Write a standalone printable local HTML report")
    dairy.add_argument("--title", help="Optional report title (requires --html)")
    invest = sub.add_parser("investment", help="Periodic cash flow, NPV, conventional IRR and payback")
    invest.add_argument("discount_rate_pct")
    invest.add_argument("cash_flows", nargs="+")
    invest_fmt = invest.add_mutually_exclusive_group()
    invest_fmt.add_argument("--csv", action="store_true", help="Export numeric cash-flow rows")
    invest_fmt.add_argument("--html", action="store_true", help="Write a standalone printable local HTML report")
    invest.add_argument("--title", help="Optional report title (requires --html)")
    financing = sub.add_parser("financing", help="Monthly PRICE or SAC amortization schedule")
    financing.add_argument("principal")
    financing.add_argument("monthly_rate_pct")
    financing.add_argument("months", type=int)
    financing.add_argument("--method", choices=("PRICE", "SAC"), default="PRICE")
    financing_fmt = financing.add_mutually_exclusive_group()
    financing_fmt.add_argument("--csv", action="store_true", help="Export monthly installments")
    financing_fmt.add_argument("--html", action="store_true", help="Write a standalone printable local HTML report")
    financing.add_argument("--title", help="Optional report title (requires --html)")
    risk = sub.add_parser("risk", help="Monte Carlo single-activity operating result")
    for field in ("quantity", "price", "variable-cost", "fixed-cost"):
        risk.add_argument("--" + field, nargs=3, required=True, metavar=("LOW", "MODE", "HIGH"))
    risk.add_argument("--coupling", default="0")
    risk.add_argument("--samples", type=int, default=10000)
    risk.add_argument("--seed", type=int, default=42)
    risk.add_argument("--html", action="store_true", help="Write a standalone printable local HTML report")
    risk.add_argument("--title", help="Optional report title (requires --html)")
    sub.add_parser("budget-template", help="Write fictional monthly input CSV template")
    liquidity = sub.add_parser("liquidity", help="Analyze a local 12-month budget CSV")
    liquidity.add_argument("path", help="Local UTF-8 CSV file")
    liquidity.add_argument("--opening-cash", default="0")
    liquidity.add_argument("--reserve", default="0")
    liquidity.add_argument("--receipts-shock", default="-20")
    liquidity.add_argument("--cost-shock", default="15")
    liquidity_fmt = liquidity.add_mutually_exclusive_group()
    liquidity_fmt.add_argument("--csv", action="store_true", help="Write both monthly scenario reports")
    liquidity_fmt.add_argument("--html", action="store_true", help="Write a standalone printable local HTML report")
    liquidity.add_argument("--title", help="Optional report title (requires --html)")
    regional = sub.add_parser("regional", help="Two-year regional IBGE benchmark")
    regional.add_argument("product", choices=REGIONAL_PRODUCTS)
    regional.add_argument("geography_code")
    regional.add_argument("year", type=int)
    regional_format = regional.add_mutually_exclusive_group()
    regional_format.add_argument("--csv", action="store_true", help="Export comparative indicators as CSV")
    regional_format.add_argument("--html", action="store_true", help="Export a static local HTML report")
    economics = sub.add_parser("economics", help="COE, COT, CT and economic margins")
    economics.add_argument("revenue")
    economics.add_argument("operating_expenses")
    for key in ("administrative-expenses", "working-capital-interest", "depreciation",
                "management-remuneration", "own-fixed-capital-opportunity",
                "own-working-capital-opportunity", "land-opportunity"):
        economics.add_argument("--" + key, default="0")
    economics.add_argument("--quantity")
    economics.add_argument("--html", action="store_true", help="Write a standalone printable local HTML report")
    economics.add_argument("--title", help="Optional report title (requires --html)")
    partial = sub.add_parser("partial-budget", help="Incremental result of a proposed change")
    for key in ("added_revenue", "reduced_costs", "added_costs", "lost_revenue"):
        partial.add_argument(key)
    partial.add_argument("--html", action="store_true", help="Write a standalone printable local HTML report")
    partial.add_argument("--title", help="Optional report title (requires --html)")
    depreciation = sub.add_parser("depreciation", help="Straight-line economic depreciation")
    for key in ("acquisition_value", "residual_value", "useful_life_years"):
        depreciation.add_argument(key)
    depreciation.add_argument("--period-years", default="1")
    capital = sub.add_parser("capital-cost", help="Simple prorated own capital opportunity cost")
    capital.add_argument("average_own_capital")
    capital.add_argument("annual_rate_pct")
    capital.add_argument("--period-years", default="1")
    whole = sub.add_parser("whole-farm", help="Consolidate local enterprise budgets")
    whole.add_argument("path", help="Local UTF-8 JSON file")
    whole.add_argument("--html", action="store_true", help="Write a standalone printable local HTML report")
    whole.add_argument("--title", help="Optional report title (requires --html)")
    diagnosis = sub.add_parser("financial-diagnosis", help="Annual balance and income ratios")
    diagnosis.add_argument("path", help="Local UTF-8 JSON file")
    diagnosis.add_argument("--html", action="store_true", help="Write a standalone printable local HTML report")
    diagnosis.add_argument("--title", help="Optional report title (requires --html)")
    capacity = sub.add_parser("field-capacity", help="Metric field capacity and work hours")
    for key in ("width_m","speed_kmh","field_efficiency_pct","area_ha"):
        capacity.add_argument(key)
    machinery = sub.add_parser("machinery", help="Annual ownership versus custom hire")
    for key in ("current_value","residual_value","remaining_life_years","annual_capital_rate_pct","annual_hours"):
        machinery.add_argument(key)
    for key in ("annual-other-fixed-costs","fuel-litres-per-hour","fuel-price-per-litre",
                "repairs-per-hour","lubricants-per-hour","labor-per-hour",
                "other-operating-per-hour","custom-fixed-cost"):
        machinery.add_argument("--"+key,default="0")
    machinery.add_argument("--custom-cost-per-hour",required=True)
    machinery.add_argument("--maximum-own-hours")
    machinery.add_argument("--html", action="store_true", help="Write a standalone printable local HTML report")
    machinery.add_argument("--title", help="Optional report title (requires --html)")
    land = sub.add_parser("land-payments", help="Compare economic land-use payments")
    for key in ("area_ha","yield_per_ha","unit_price","nonland_cost_per_ha"):
        land.add_argument(key)
    land.add_argument("--target-per-ha",default="0")
    land.add_argument("--offer",action="append",nargs=3,default=[],metavar=("CODE","KIND","AMOUNT"))
    land.add_argument("--html", action="store_true", help="Write a standalone printable local HTML report")
    land.add_argument("--title", help="Optional report title (requires --html)")
    plan = sub.add_parser("optimize-plan", help="Certified small continuous resource allocation")
    plan.add_argument("path",help="Local UTF-8 JSON file")
    plan.add_argument("--html", action="store_true", help="Write a standalone printable local HTML report")
    plan.add_argument("--title", help="Optional report title (requires --html)")
    crop = sub.add_parser("crop-season", help="Crop season budget per hectare and marketed unit")
    for key in ("area_ha","sold_yield_per_ha","unit_price","coe_per_ha"):
        crop.add_argument(key)
    for key,default in (("cot-additions-per-ha","0"),("ct-additions-per-ha","0"),
                        ("yield-change-pct","-20"),("price-change-pct","-10"),("coe-change-pct","10")):
        crop.add_argument("--"+key,default=default)
    crop.add_argument("--html", action="store_true", help="Write a standalone printable local HTML report")
    crop.add_argument("--title", help="Optional report title (requires --html)")
    seasonal = sub.add_parser("seasonal-credit", help="Seasonal equal-principal fixed-rate schedule")
    seasonal.add_argument("principal")
    seasonal.add_argument("annual_effective_rate_pct")
    for key in ("first_principal_month","interval_months","principal_installments"):
        seasonal.add_argument(key,type=int)
    seasonal.add_argument("--grace-interest",choices=("at_first_payment","monthly"),default="at_first_payment")
    seasonal.add_argument("--html", action="store_true", help="Write a standalone printable local HTML report")
    seasonal.add_argument("--title", help="Optional report title (requires --html)")
    crop_cash = sub.add_parser("crop-cash", help="Explicitly timed crop receipts and operating payments CSV")
    for key in ("receipts","operating_payments"):
        crop_cash.add_argument(key)
    for key in ("receipt_month","first_cost_month","last_cost_month"):
        crop_cash.add_argument(key,type=int)
    credit_cash = sub.add_parser("credit-cash", help="Seasonal loan cash columns CSV")
    credit_cash.add_argument("principal")
    credit_cash.add_argument("annual_effective_rate_pct")
    for key in ("first_principal_month","interval_months","principal_installments"):
        credit_cash.add_argument(key,type=int)
    credit_cash.add_argument("--grace-interest",choices=("at_first_payment","monthly"),default="at_first_payment")
    credit_cash.add_argument("--release-month",type=int,required=True)
    credit_cash.add_argument("--disbursement",choices=("include","exclude"),required=True)
    merge = sub.add_parser("merge-budget", help="Replace crop or credit columns, never add")
    merge.add_argument("base")
    merge.add_argument("component")
    merge.add_argument("scope",choices=("crop","credit"))
    project = sub.add_parser("project-report", help="Consolidated local multi-period cash report")
    project.add_argument("path")
    project.add_argument("--html", action="store_true", help="Write a standalone printable local HTML report")
    csv_market = sub.add_parser("market-import-csv", help="Convert a normalized local market CSV")
    csv_market.add_argument("path")
    deral = sub.add_parser("market-import-deral", help="Convert an official DERAL XLS obtained locally")
    deral.add_argument("path")
    sub.add_parser("market-deral", help="Explicit local download and conversion of historical DERAL XLS")
    sub.add_parser("market-ipca", help="Explicit download of official national IPCA index from SIDRA")
    ratio = sub.add_parser("market-ratio", help="Compare two local physical price series by zero-based index")
    ratio.add_argument("path")
    ratio.add_argument("numerator",type=int)
    ratio.add_argument("denominator",type=int)
    market = sub.add_parser("market-summary", help="Summarize a local market price series file")
    market.add_argument("path")
    market_prof = sub.add_parser("market-profile", help="Historical price profile across local market series")
    market_prof.add_argument("path")
    market_prof.add_argument("--days", type=int, default=0, help="Lookback days anchored to each series latest date")
    market_prof.add_argument("--as-of", help="Reference date YYYY-MM-DD")
    market_prof.add_argument("--html", action="store_true", help="Write a standalone printable local HTML profile report")
    market_prof.add_argument("--title", help="Optional report title (requires --html)")
    market_corr = sub.add_parser("market-correlation", help="Pearson correlation of exact common return intervals")
    market_corr.add_argument("path")
    market_corr.add_argument("left", type=int)
    market_corr.add_argument("right", type=int)
    market_corr.add_argument("--days", type=int, default=0, help="Lookback days anchored to latest shared date")
    market_corr.add_argument("--as-of", help="Reference date YYYY-MM-DD")
    cepea = sub.add_parser("market-fetch-cepea", help="Explicit local noncommercial CEPEA query via optional agrobr")
    cepea.add_argument("product", choices=sorted(CEPEA_PRODUCTS))
    cepea.add_argument("start")
    cepea.add_argument("end")
    cepea.add_argument("--praca")
    cepea.add_argument("--noncommercial", action="store_true")
    sub.add_parser("study-template", help="Write a fictional multi-case study JSON")
    study_pack = sub.add_parser("study-pack", help="Combine local cash projects and optional module assumptions")
    study_pack.add_argument("--baseline", required=True)
    study_pack.add_argument("--case", action="append", nargs=3, required=True, metavar=("CODE","PROJECT","MODULES_OR_DASH"))
    study_report = sub.add_parser("study-report", help="Compare complete local study alternatives")
    study_report.add_argument("path")
    study_report.add_argument("--html", action="store_true")
    study_report.add_argument("--audience", choices=("producer","analyst"), default="analyst")
    reconciliation = sub.add_parser("reconcile", help="Recalculate sales, short futures and internal transfers")
    reconciliation.add_argument("path")
    export = reconciliation.add_mutually_exclusive_group()
    export.add_argument("--csv", action="store_true", help="Write the reconciled 12-month cash budget")
    export.add_argument("--exposure-csv", action="store_true",
                        help="Write physical receipts, short futures movements and monthly balances")
    export.add_argument("--html", action="store_true", help="Write a standalone printable HTML report")
    reconciliation.add_argument("--title", help="Optional report title (requires --html)")
    activity = sub.add_parser("apply-activity", help="Add one dated crop or livestock activity to a project")
    activity.add_argument("project")
    activity.add_argument("start")
    activity.add_argument("activity_file")
    activity.add_argument("--suffix", default="")
    activity.add_argument("--replace", action="store_true")
    project_budget_cmd = sub.add_parser("project-budget", help="Export consolidated period budget CSV")
    project_budget_cmd.add_argument("path")
    project_budget_cmd.add_argument("start")
    conab = sub.add_parser("agrobr-conab", help="Validate local agrobr CONAB survey reference CSV")
    conab.add_argument("path")
    conab_fetch = sub.add_parser("agrobr-fetch-conab", help="Explicit optional public CONAB query through agrobr")
    for key in ("product","season","uf"):
        conab_fetch.add_argument(key)
    conab_fetch.add_argument("survey",type=int)
    conab_fetch.add_argument("--csv",action="store_true")
    dated = sub.add_parser("dated-credit", help="Complete dated seasonal payment CSV")
    dated.add_argument("principal")
    dated.add_argument("annual_effective_rate_pct")
    for key in ("first_principal_month","interval_months","principal_installments"):
        dated.add_argument(key,type=int)
    dated.add_argument("--grace-interest",choices=("at_first_payment","monthly"),default="at_first_payment")
    dated.add_argument("--release-start",required=True)
    dated.add_argument("--disbursement",choices=("include","exclude"),required=True)
    fixed_dated = sub.add_parser("dated-financing", help="Complete dated PRICE or SAC payment CSV")
    fixed_dated.add_argument("principal")
    fixed_dated.add_argument("monthly_rate_pct")
    fixed_dated.add_argument("months", type=int)
    fixed_dated.add_argument("--method", choices=("PRICE", "SAC"), required=True)
    fixed_dated.add_argument("--release-start", required=True)
    fixed_dated.add_argument("--disbursement", choices=("include", "exclude"), required=True)
    apply = sub.add_parser("apply-debt-schedule", help="Replace a credit code across contiguous project periods")
    apply.add_argument("project")
    apply.add_argument("schedule")
    apply.add_argument("code")
    sched_crop = sub.add_parser("scheduled-crop-cash", help="Explicitly scheduled multi-month crop cash CSV")
    sched_crop.add_argument("receipts")
    sched_crop.add_argument("operating_payments")
    sched_crop.add_argument("--receipt-share", action="append", required=True, metavar="MONTH:PCT")
    sched_crop.add_argument("--operating-share", action="append", required=True, metavar="MONTH:PCT")
    integrated = sub.add_parser("integrated-crop-plan", help="Integrated crop season, seasonal credit, and 12-month liquidity")
    for key in ("area_ha", "sold_yield_per_ha", "unit_price", "coe_per_ha"):
        integrated.add_argument(key)
    for key, default in (("cot-additions-per-ha", "0"), ("ct-additions-per-ha", "0"),
                         ("yield-change-pct", "-20"), ("price-change-pct", "-10"), ("coe-change-pct", "10")):
        integrated.add_argument("--" + key, default=default)
    integrated.add_argument("--receipt-share", action="append", required=True, metavar="MONTH:PCT")
    integrated.add_argument("--operating-share", action="append", required=True, metavar="MONTH:PCT")
    integrated.add_argument("--credit-principal")
    integrated.add_argument("--credit-annual-rate-pct")
    integrated.add_argument("--credit-first-principal-month", type=int)
    integrated.add_argument("--credit-interval-months", type=int)
    integrated.add_argument("--credit-principal-installments", type=int)
    integrated.add_argument("--credit-grace-interest", choices=("at_first_payment", "monthly"), default=None)
    integrated.add_argument("--credit-release-month", type=int)
    integrated.add_argument("--credit-disbursement", choices=("include", "exclude"))
    integrated.add_argument("--opening-cash", default="0")
    integrated.add_argument("--minimum-reserve", default="0")
    integrated.add_argument("--other-months", help="Local 12-month budget CSV with only taxes_withdrawals/capital_spending")
    integrated_fmt = integrated.add_mutually_exclusive_group()
    integrated_fmt.add_argument("--csv", choices=("base", "stress"), help="Export base or stress 12-month budget CSV")
    integrated_fmt.add_argument("--html", action="store_true", help="Write a standalone printable local HTML report")
    cost_refs = sub.add_parser("cost-references", help="Inspect, filter, or export a local Conab cost report")
    cost_refs.add_argument("path", help="Local Conab JSON report generated by normalize_conab_costs.py")
    cost_refs.add_argument("--product", default="")
    cost_refs.add_argument("--uf", default="")
    cost_refs.add_argument("--municipality", default="")
    cost_refs.add_argument("--harvest", default="")
    cost_refs.add_argument("--technical", default="")
    cost_refs.add_argument("--min-yield")
    cost_refs.add_argument("--max-yield")
    cost_refs.add_argument("--from-month", default="")
    cost_refs.add_argument("--to-month", default="")
    cost_refs.add_argument("--as-of")
    cost_refs.add_argument("--export-sheet", help="Export one filtered accepted sheet as portable JSON")
    cost_cmp = sub.add_parser("cost-compare", help="Compare local Conab cost references with compatible producer prices")
    cost_cmp.add_argument("cost_path", help="Local Conab JSON report")
    cost_cmp.add_argument("market_path", help="Local agrofinbr-market-v1 JSON file")
    cost_cmp.add_argument("--sheet", help="Restrict comparison to one accepted worksheet name")
    cost_cmp.add_argument("--confirm-commercial-compatibility", action="store_true", help="Explicitly confirm comparable quality, harvest, and commercial terms")
    cost_cmp.add_argument("--area-ha", help="Optional planned area (ha) for a single matched reference scenario")
    cost_cmp.add_argument("--as-of")
    cost_cmp_fmt = cost_cmp.add_mutually_exclusive_group()
    cost_cmp_fmt.add_argument("--csv", action="store_true", help="Export confirmed cost-vs-price comparisons as CSV")
    cost_cmp_fmt.add_argument("--html", action="store_true", help="Write a standalone printable local HTML comparison report")
    hedge_cmd = sub.add_parser("hedge", help="Illustrative BRL commodity hedge sizing and cash stress")
    hedge_cmd.add_argument("--contract", choices=("BGI", "CCM"), required=True)
    hedge_cmd.add_argument("--side", choices=("sell", "buy"), required=True)
    for flag in ("--expected", "--conservative", "--actual", "--cover-pct", "--other-net",
                 "--future-entry", "--future-exit", "--basis", "--strike", "--premium"):
        hedge_cmd.add_argument(flag, required=True)
    for flag in ("--futures-fee", "--option-fee", "--collateral", "--adverse-move", "--cash-available", "--target"):
        hedge_cmd.add_argument(flag, default="0")
    hedge_cmd.add_argument("--html", action="store_true", help="Write a standalone printable local HTML hedge report")
    hedge_cmd.add_argument("--title", help="Optional report title (requires --html)")
    ins_cmd = sub.add_parser("insurance", help="Hypothetical yield insurance simulation")
    for key in (
        "area_ha",
        "expected_yield_per_ha",
        "actual_yield_per_ha",
        "sale_price",
        "costs",
        "coverage_pct",
        "insured_unit_value",
        "maximum_indemnity",
        "fixed_deductible",
        "producer_premium",
    ):
        ins_cmd.add_argument(key)
    ins_cmd.add_argument("--covered-event", choices=("yes", "no"), required=True,
                         help="Whether the simulated event is covered under the assumed policy")
    ins_cmd.add_argument("--html", action="store_true", help="Write a standalone printable local HTML report")
    ins_cmd.add_argument("--title", help="Optional report title (requires --html)")
    pp_cmd = sub.add_parser("price-protection", help="Compare physical, short futures, and put option at expiry")
    for key in (
        "actual_sold_quantity",
        "spot_price",
        "physical_costs",
        "protected_quantity",
        "futures_entry",
        "futures_exit",
        "put_strike",
        "put_premium_per_unit",
    ):
        pp_cmd.add_argument(key)
    pp_cmd.add_argument("--futures-fees", default="0")
    pp_cmd.add_argument("--put-fees", default="0")
    pp_cmd.add_argument("--html", action="store_true", help="Write a standalone printable local HTML report")
    pp_cmd.add_argument("--title", help="Optional report title (requires --html)")
    feed_cmd = sub.add_parser("feed-budget", help="Livestock diet physical and financial budget")
    feed_cmd.add_argument("animal_days")
    feed_cmd.add_argument(
        "--ingredient",
        action="append",
        required=True,
        metavar="CONSUMED:DM:CP:PRICE[:LOSS]",
    )
    feed_cmd.add_argument("--output-units", default="0")
    feed_cmd.add_argument("--html", action="store_true", help="Write a standalone printable local HTML report")
    feed_cmd.add_argument("--title", help="Optional report title (requires --html)")
    args = parser.parse_args(argv)
    try:
        if args.command == "sgs":
            result = [asdict(x) for x in sgs(args.series, args.start, args.end)]
        elif args.command == "sidra":
            result = [asdict(x) for x in sidra(args.path)]
        elif args.command == "budget":
            result = asdict(farm_budget(args.quantity, args.price, args.variable_cost_per_unit, args.fixed_cost))
        elif args.command == "credit-year":
            if args.title is not None and not args.html:
                raise ValueError("--title requires --html.")
            if args.from_csv is not None:
                if args.end_month is None:
                    raise ValueError("--from-csv requires --end-month.")
                report = read_credit_window(_local_text(args.from_csv, MAX_CREDIT_CSV_BYTES),
                                            args.year, args.end_month)
            elif args.end_month is not None:
                report = rural_credit_window(args.year, args.end_month)
            else:
                report = rural_credit_crop_year(args.year) if args.crop_year else rural_credit_year(args.year)
            if args.csv:
                _write_utf8(credit_csv(report))
                return 0
            if args.html:
                _write_utf8(rural_credit_report_html(report, title=args.title))
                return 0
            result = asdict(report)
        elif args.command == "stress":
            rows = stress_test(args.quantity, args.price, args.variable_cost_per_unit, args.fixed_cost)
            if args.html:
                _write_utf8(scenario_html(rows))
                return 0
            result = [asdict(row) for row in rows]
        elif args.command in ("feedlot", "dairy"):
            if args.title is not None and not args.html:
                raise ValueError("--title requires --html.")
            inputs = {k: v for k, v in vars(args).items() if k not in ("command", "html", "title")}
            res = feedlot_budget(**inputs) if args.command == "feedlot" else dairy_budget(**inputs)
            if args.html:
                fn = feedlot_report_html if args.command == "feedlot" else dairy_report_html
                _write_utf8(fn(res, title=args.title))
                return 0
            result = asdict(res)
        elif args.command == "investment":
            if args.title is not None and not args.html:
                raise ValueError("--title requires --html.")
            report = evaluate_investment(args.cash_flows, args.discount_rate_pct)
            if args.csv:
                _write_utf8(investment_csv(report))
                return 0
            if args.html:
                _write_utf8(investment_report_html(report, title=args.title))
                return 0
            result = asdict(report)
        elif args.command == "financing":
            if args.title is not None and not args.html:
                raise ValueError("--title requires --html.")
            report = financing_schedule(args.principal, args.monthly_rate_pct, args.months, args.method)
            if args.csv:
                _write_utf8(financing_csv(report))
                return 0
            if args.html:
                _write_utf8(financing_report_html(report, title=args.title))
                return 0
            result = asdict(report)
        elif args.command == "risk":
            if args.title is not None and not args.html:
                raise ValueError("--title requires --html.")
            inputs = RiskAssumptions(Triangular(*args.quantity), Triangular(*args.price),
                                     Triangular(*args.variable_cost), Triangular(*args.fixed_cost),
                                     args.coupling)
            res = simulate_risk(inputs, samples=args.samples, seed=args.seed)
            if args.html:
                _write_utf8(risk_report_html(res, title=args.title))
                return 0
            result = asdict(res)
        elif args.command == "budget-template":
            _write_utf8(budget_template_csv())
            return 0
        elif args.command == "liquidity":
            if args.title is not None and not args.html:
                raise ValueError("--title requires --html.")
            reports = liquidity_stress(read_budget_csv(args.path), args.opening_cash,
                                       args.reserve, receipts_change_pct=args.receipts_shock,
                                       operating_costs_change_pct=args.cost_shock)
            if args.csv:
                _write_utf8(liquidity_csv(reports))
                return 0
            if args.html:
                _write_utf8(liquidity_report_html(reports["base"], reports["stress"], title=args.title))
                return 0
            result = {name: asdict(report) for name, report in reports.items()}
        elif args.command == "regional":
            report = regional_benchmark(args.product, args.geography_code, args.year)
            if args.csv:
                _write_utf8(regional_csv(report))
                return 0
            if args.html:
                _write_utf8(regional_html(report))
                return 0
            result = asdict(report)
        elif args.command in ("economics", "partial-budget", "depreciation", "capital-cost"):
            if args.command in ("economics", "partial-budget") and args.title is not None and not args.html:
                raise ValueError("--title requires --html.")
            inputs = {k: v for k, v in vars(args).items() if k not in ("command", "html", "title")}
            if args.command == "economics":
                res = economic_budget(**inputs)
                if args.html:
                    _write_utf8(economics_report_html(res, title=args.title))
                    return 0
                result = asdict(res)
            elif args.command == "partial-budget":
                res = partial_budget(**inputs)
                if args.html:
                    _write_utf8(partial_budget_report_html(res, title=args.title))
                    return 0
                result = asdict(res)
            elif args.command == "depreciation":
                result = {"depreciation": straight_line_depreciation(**inputs)}
            else:
                result = {"opportunity_cost": capital_opportunity_cost(**inputs)}
        elif args.command == "whole-farm":
            if args.title is not None and not args.html:
                raise ValueError("--title requires --html.")
            wf = read_whole_farm(args.path)
            if args.html:
                _write_utf8(whole_farm_report_html(wf, title=args.title))
                return 0
            result = asdict(wf)
        elif args.command == "financial-diagnosis":
            if args.title is not None and not args.html:
                raise ValueError("--title requires --html.")
            diag = read_financial_diagnosis(args.path)
            if args.html:
                _write_utf8(financial_diagnosis_report_html(diag, title=args.title))
                return 0
            result = asdict(diag)
        elif args.command == "field-capacity":
            inputs = {k: v for k, v in vars(args).items() if k != "command"}
            result = asdict(field_capacity(**inputs))
        elif args.command == "machinery":
            if args.title is not None and not args.html:
                raise ValueError("--title requires --html.")
            inputs = {k: v for k, v in vars(args).items() if k not in ("command", "html", "title")}
            res = compare_machinery(**inputs)
            if args.html:
                _write_utf8(machinery_report_html(res, title=args.title))
                return 0
            result = asdict(res)
        elif args.command == "land-payments":
            if args.title is not None and not args.html:
                raise ValueError("--title requires --html.")
            res = compare_land_payments(
                args.area_ha, args.yield_per_ha, args.unit_price,
                args.nonland_cost_per_ha, target_per_ha=args.target_per_ha,
                offers=[LandPayment(*v) for v in args.offer],
            )
            if args.html:
                _write_utf8(leasing_report_html(res, title=args.title))
                return 0
            result = asdict(res)
        elif args.command == "optimize-plan":
            if args.title is not None and not args.html:
                raise ValueError("--title requires --html.")
            res = read_farm_plan(args.path)
            if args.html:
                _write_utf8(planning_report_html(res, title=args.title))
                return 0
            result = asdict(res)
        elif args.command == "crop-season":
            if args.title is not None and not args.html:
                raise ValueError("--title requires --html.")
            inputs = {k: v for k, v in vars(args).items() if k not in ("command", "html", "title")}
            res = crop_season(**inputs)
            if args.html:
                _write_utf8(crop_season_report_html(res, title=args.title))
                return 0
            result = asdict(res)
        elif args.command == "seasonal-credit":
            if args.title is not None and not args.html:
                raise ValueError("--title requires --html.")
            inputs = {k: v for k, v in vars(args).items() if k not in ("command", "html", "title")}
            res = seasonal_credit(**inputs)
            if args.html:
                _write_utf8(seasonal_credit_report_html(res, title=args.title))
                return 0
            result = asdict(res)
        elif args.command == "crop-cash":
            _write_utf8(budget_csv(crop_cash_budget(**{k:v for k,v in vars(args).items() if k!="command"})))
            return 0
        elif args.command == "credit-cash":
            r=seasonal_credit(args.principal,args.annual_effective_rate_pct,args.first_principal_month,
                              args.interval_months,args.principal_installments,grace_interest=args.grace_interest)
            component=credit_cash_budget(r,release_month=args.release_month,include_disbursement=args.disbursement=="include")
            print(f"Payments after horizon: {component.payments_after_horizon}; total BRL {component.debt_service_after_horizon}",file=sys.stderr)
            _write_utf8(budget_csv(component.months))
            return 0
        elif args.command == "merge-budget":
            _write_utf8(budget_csv(replace_budget_columns(read_budget_csv(args.base),
                                                          read_budget_csv(args.component),args.scope)))
            return 0
        elif args.command == "project-report":
            report = analyze_project(read_project(args.path))
            if args.html:
                _write_utf8(project_report_html(report))
                return 0
            result = asdict(report)
            for item, period in zip(result["periods"], report.periods):
                item["activity_impacts"] = [asdict(row) for row in activity_impacts(period)]
        elif args.command == "reconcile":
            if args.title is not None and not args.html:
                raise ValueError("--title requires --html.")
            scenario = parse_reconciliation(_local_text(args.path, MAX_PROJECT_BYTES))
            if args.html:
                _write_utf8(reconciliation_report_html(scenario, title=args.title))
                return 0
            if args.exposure_csv:
                _write_utf8(exposure_csv(scenario))
                return 0
            if args.csv:
                _write_utf8(budget_csv(CashMonth(*(getattr(m, k) for k in CASH_FIELDS))
                                       for m in scenario.reconciled.rows))
                return 0
            result = asdict(scenario)
        elif args.command == "apply-activity":
            merged = apply_activity(read_project(args.project), args.start,
                                    _local_text(args.activity_file, 4096),
                                    suffix=args.suffix, replace=args.replace)
            _write_utf8(project_json(merged))
            return 0
        elif args.command == "market-import-csv":
            _write_utf8(market_json(normalized_market_csv(_local_text(args.path, 2*1024*1024))))
            return 0
        elif args.command == "market-import-deral":
            _write_utf8(market_json(read_deral_history(args.path)))
            return 0
        elif args.command == "market-deral":
            _write_utf8(market_json(download_deral()))
            return 0
        elif args.command == "market-ipca":
            _write_utf8(json.dumps(download_ipca(), ensure_ascii=True)+"\n")
            return 0
        elif args.command == "market-ratio":
            result = [{"date":d,"ratio":str(v)} for d,v in trade_ratio(read_market(args.path),args.numerator,args.denominator)]
        elif args.command == "market-summary":
            result = [asdict(r) for r in summarize_market(read_market(args.path))]
        elif args.command == "market-profile":
            if args.title is not None and not args.html:
                raise ValueError("--title requires --html.")
            profiles = historical_price_profiles(
                read_market(args.path, as_of=args.as_of),
                as_of=args.as_of,
                days=args.days,
            )
            if args.html:
                _write_utf8(market_profile_html(profiles, title=args.title))
                return 0
            result = [asdict(r) for r in profiles]
        elif args.command == "market-correlation":
            result = asdict(
                market_return_correlation(
                    read_market(args.path, as_of=args.as_of),
                    args.left,
                    args.right,
                    as_of=args.as_of,
                    days=args.days,
                )
            )
        elif args.command == "market-fetch-cepea":
            _write_utf8(market_json(fetch_cepea_market(args.product,args.start,args.end,
                                                             praca=args.praca,noncommercial=args.noncommercial)))
            return 0
        elif args.command == "study-template":
            _write_utf8(study_json(study_template()))
            return 0
        elif args.command == "study-pack":
            _write_utf8(study_json(pack_study(args.baseline,args.case)))
            return 0
        elif args.command == "study-report":
            report = analyze_study(read_study(args.path))
            if args.html:
                _write_utf8(study_report_html(report,audience=args.audience))
                return 0
            result = asdict(report)
        elif args.command == "project-budget":
            _write_utf8(budget_csv(project_budget(read_project(args.path),args.start)))
            return 0
        elif args.command == "agrobr-conab":
            result = [asdict(x) for x in read_agrobr_conab_csv(args.path)]
        elif args.command == "agrobr-fetch-conab":
            r = fetch_agrobr_conab(args.product,args.season,args.uf,args.survey)
            if args.csv:
                _write_utf8(conab_reference_csv((r,)))
                return 0
            result = asdict(r)
        elif args.command == "dated-credit":
            r=seasonal_credit(args.principal,args.annual_effective_rate_pct,args.first_principal_month,
                              args.interval_months,args.principal_installments,grace_interest=args.grace_interest)
            _write_utf8(seasonal_schedule_csv(r,args.release_start,include_disbursement=args.disbursement=="include"))
            return 0
        elif args.command == "dated-financing":
            r = financing_schedule(args.principal, args.monthly_rate_pct, args.months, args.method)
            _write_utf8(financing_dated_schedule_csv(r, args.release_start,
                                                    include_disbursement=args.disbursement == "include"))
            return 0
        elif args.command == "apply-debt-schedule":
            _write_utf8(project_json(apply_debt_schedule(read_project(args.project),args.code,
                                                               read_debt_schedule(args.schedule))))
            return 0
        elif args.command == "scheduled-crop-cash":
            _write_utf8(budget_csv(scheduled_crop_cash_budget(
                args.receipts,
                args.operating_payments,
                receipt_schedule=_parse_month_shares(args.receipt_share, "receipt share"),
                operating_schedule=_parse_month_shares(args.operating_share, "operating share"),
            )))
            return 0
        elif args.command == "integrated-crop-plan":
            season = crop_season(
                args.area_ha,
                args.sold_yield_per_ha,
                args.unit_price,
                args.coe_per_ha,
                cot_additions_per_ha=args.cot_additions_per_ha,
                ct_additions_per_ha=args.ct_additions_per_ha,
                yield_change_pct=args.yield_change_pct,
                price_change_pct=args.price_change_pct,
                coe_change_pct=args.coe_change_pct,
            )
            credit_required = (
                args.credit_principal,
                args.credit_annual_rate_pct,
                args.credit_first_principal_month,
                args.credit_interval_months,
                args.credit_principal_installments,
                args.credit_release_month,
                args.credit_disbursement,
            )
            if any(v is not None for v in (*credit_required, args.credit_grace_interest)):
                if any(v is None for v in credit_required):
                    raise ValueError("Provide all seasonal credit options together or omit all of them.")
                credit_obj = seasonal_credit(
                    args.credit_principal,
                    args.credit_annual_rate_pct,
                    args.credit_first_principal_month,
                    args.credit_interval_months,
                    args.credit_principal_installments,
                    grace_interest=args.credit_grace_interest or "at_first_payment",
                )
                release_month = args.credit_release_month
                include_disbursement = args.credit_disbursement == "include"
            else:
                credit_obj = None
                release_month = None
                include_disbursement = None
            other_months = read_budget_csv(args.other_months) if args.other_months else None
            plan = integrated_crop_credit_plan(
                season,
                receipt_schedule=_parse_month_shares(args.receipt_share, "receipt share"),
                operating_payment_schedule=_parse_month_shares(args.operating_share, "operating share"),
                credit=credit_obj,
                release_month=release_month,
                include_disbursement=include_disbursement,
                opening_cash=args.opening_cash,
                minimum_reserve=args.minimum_reserve,
                other_months=other_months,
            )
            if args.csv:
                _write_utf8(budget_csv(plan.months_base if args.csv == "base" else plan.months_stress))
                return 0
            if args.html:
                _write_utf8(integrated_crop_plan_html(plan))
                return 0
            result = asdict(plan)
        elif args.command == "cost-references":
            summary = read_cost_report(args.path, as_of=args.as_of)
            filtered = filter_cost_references(
                summary.accepted,
                product=args.product,
                uf=args.uf,
                municipality=args.municipality,
                harvest=args.harvest,
                technical=args.technical,
                min_productivity_kg_ha=args.min_yield,
                max_productivity_kg_ha=args.max_yield,
                from_month=args.from_month,
                to_month=args.to_month,
            )
            if args.export_sheet is not None:
                matches = [r for r in filtered if r.sheet == args.export_sheet]
                if len(matches) != 1:
                    raise ValueError(f"Accepted sheet {args.export_sheet!r} not found in filtered references.")
                _write_utf8(portable_cost_reference_json(matches[0]))
                return 0
            result = {
                "source": summary.source,
                "source_url": summary.source_url,
                "source_sha256": summary.source_sha256,
                "worksheets": summary.worksheets,
                "accepted_total": len(summary.accepted),
                "review_count": summary.review_count,
                "index_count": summary.index_count,
                "matched_count": len(filtered),
                "references": [asdict(r) for r in filtered],
            }
        elif args.command == "cost-compare":
            report = read_cost_report(args.cost_path, as_of=args.as_of)
            refs = report.accepted
            if args.sheet is not None:
                refs = tuple(r for r in refs if r.sheet == args.sheet)
                if not refs:
                    raise ValueError(f"Accepted sheet {args.sheet!r} not found in cost report.")
            market_data = read_market(args.market_path, as_of=args.as_of)
            if not args.confirm_commercial_compatibility:
                if args.csv or args.html or args.area_ha is not None:
                    raise ValueError(
                        "Confirm commercial compatibility with --confirm-commercial-compatibility before computing or exporting comparisons."
                    )
                candidates = []
                for r in refs:
                    matched_prices = match_cost_prices(r, market_data, as_of=args.as_of)
                    if matched_prices:
                        candidates.append(
                            {
                                "reference_key": r.key,
                                "sheet": r.sheet,
                                "municipality": r.municipality,
                                "uf": r.uf,
                                "harvest": r.harvest,
                                "reference_month": r.reference_month,
                                "matches": [asdict(m) for m in matched_prices],
                            }
                        )
                result = {
                    "commercial_compatibility_confirmed": False,
                    "matched_references": len(candidates),
                    "candidates": candidates,
                }
            else:
                comparisons = compare_costs_to_market(
                    refs,
                    market_data,
                    commercial_compatibility_confirmed=True,
                    as_of=args.as_of,
                )
                scenario = None
                if args.area_ha is not None:
                    if len(comparisons) != 1:
                        raise ValueError("Select a single matched reference (e.g. with --sheet) when using --area-ha.")
                    scenario = reference_cost_scenario(
                        comparisons[0].reference,
                        args.area_ha,
                        comparisons[0].price_match.price,
                    )
                if args.csv:
                    _write_utf8(cost_comparison_csv(comparisons))
                    return 0
                if args.html:
                    _write_utf8(cost_comparison_html(comparisons, scenario=scenario))
                    return 0
                result = {
                    "commercial_compatibility_confirmed": True,
                    "comparisons": [asdict(c) for c in comparisons],
                    "scenario": None if scenario is None else asdict(scenario),
                }
        elif args.command == "hedge":
            if args.title is not None and not args.html:
                raise ValueError("--title requires --html.")
            res = hedge_scenario(
                args.contract,
                args.side,
                args.expected,
                args.conservative,
                args.actual,
                args.cover_pct,
                args.other_net,
                args.future_entry,
                args.future_exit,
                args.basis,
                args.strike,
                args.premium,
                args.futures_fee,
                args.option_fee,
                args.collateral,
                args.adverse_move,
                args.cash_available,
                target=args.target,
            )
            if args.html:
                _write_utf8(hedge_report_html(res, title=args.title))
                return 0
            result = asdict(res)
        elif args.command == "insurance":
            if args.title is not None and not args.html:
                raise ValueError("--title requires --html.")
            res = yield_insurance(
                args.area_ha,
                args.expected_yield_per_ha,
                args.actual_yield_per_ha,
                args.sale_price,
                args.costs,
                args.coverage_pct,
                args.insured_unit_value,
                args.maximum_indemnity,
                args.fixed_deductible,
                args.producer_premium,
                covered_event=args.covered_event == "yes",
            )
            if args.html:
                _write_utf8(insurance_report_html(res, title=args.title))
                return 0
            result = asdict(res)
        elif args.command == "price-protection":
            if args.title is not None and not args.html:
                raise ValueError("--title requires --html.")
            res = price_protection(
                args.actual_sold_quantity,
                args.spot_price,
                args.physical_costs,
                args.protected_quantity,
                args.futures_entry,
                args.futures_exit,
                args.put_strike,
                args.put_premium_per_unit,
                futures_fees=args.futures_fees,
                put_fees=args.put_fees,
            )
            if args.html:
                _write_utf8(price_protection_report_html(res, title=args.title))
                return 0
            result = asdict(res)
        elif args.command == "feed-budget":
            if args.title is not None and not args.html:
                raise ValueError("--title requires --html.")
            ingredients = [_parse_ingredient(spec) for spec in args.ingredient]
            res = feed_budget(ingredients, args.animal_days, args.output_units)
            if args.html:
                _write_utf8(feed_budget_report_html(res, title=args.title))
                return 0
            result = asdict(res)
        else:
            result = {"monthly_payment": loan_payment(args.principal, args.monthly_rate_pct, args.months)}
    except (DataSourceError, ValueError, ArithmeticError) as exc:
        print(str(exc), file=sys.stderr)
        return 1
    _write_utf8(json.dumps(result, ensure_ascii=False, indent=2, default=str) + "\n")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
