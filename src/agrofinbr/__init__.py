"""Brazilian public data and farm financial calculations."""
from .bcb import sgs, SERIES, Observation
from .sidra import sidra, SidraRow
from .finance import farm_budget, loan_payment, real_return, compound_return, productivity, FarmBudget
from .http import DataSourceError

from .credit import (RuralCreditMonth, RuralCreditYear, RuralCreditCropYear, rural_credit_year,
                     rural_credit_crop_year, credit_csv, RuralCreditWindow, read_credit_window,
                     rural_credit_window, MAX_CREDIT_CSV_BYTES)

from .scenarios import Scenario, ScenarioResult, DEFAULT_SCENARIOS, stress_test, scenario_html

from .livestock import FeedlotResult, DairyResult, feedlot_budget, dairy_budget, ARROBA_CARCASS_KG

from .investment import CashFlowRow, InvestmentResult, LoanInstallment, FinancingResult, evaluate_investment, compare_investments, financing_schedule, investment_csv, financing_csv

from .cashflow import CashMonth, LiquidityMonth, LiquidityReport, cash_liquidity, liquidity_stress

from .risk import Triangular, RiskAssumptions, RiskSummary, RiskResult, RiskComparison, simulate_risk, compare_risks

from .budget_io import parse_budget_csv, read_budget_csv, budget_csv, budget_template_csv, liquidity_csv

from .regional import RegionalObservation, RegionalIndicator, RegionalReport, REGIONAL_PRODUCTS, regional_benchmark, regional_csv, regional_html

from .economics import EconomicBudget, PartialBudget, economic_budget, partial_budget, straight_line_depreciation, capital_opportunity_cost

from .wholefarm import CostLayers, Activity, InternalTransfer, ActivityResult, WholeFarmResult, consolidate_farm
from .diagnosis import BalanceSheet, BalancePosition, FinancialDiagnosis, balance_position, financial_diagnosis
from .farm_io import read_whole_farm, read_financial_diagnosis

from .machinery import FieldCapacity, MachineryComparison, field_capacity, compare_machinery

from .leasing import LandPayment, LandPaymentResult, LandUseReport, compare_land_payments
from .planning import PlanActivity, ResourceLimit, Allocation, ResourceUsage, ResourceShortfall, FarmPlan, optimize_farm_plan, read_farm_plan

from .crop import CropCost, CropSeasonResult, CropSeasonComparison, crop_season

from .practical import FinishingGain, DairyCostDetail, finishing_gain, dairy_cost_detail, contractor_hour_equivalent
from .seasonal_credit import SeasonalPayment, SeasonalCredit, seasonal_credit

from .integration import (CreditCashComponent, IntegratedCropCreditPlan,
                          crop_cash_budget, credit_cash_budget,
                          integrated_crop_credit_plan, replace_budget_columns,
                          scheduled_crop_cash_budget)

from .reconciliation import ExposureEvent, Reconciliation, exposure_csv, reconcile, parse_reconciliation
from .project import (ActivityImpact, activity_impacts, apply_activity, Component, PeriodReport, ProjectReport, ConabReference, analyze_project,
                      parse_project_json, read_project, project_json, project_budget,
                      parse_agrobr_conab_csv, read_agrobr_conab_csv, fetch_agrobr_conab, conab_reference_csv)

from .decision import (InsuranceScenario, PriceProtection, FeedIngredient, FeedLine, FeedBudget,
                       BenchmarkComparison, yield_insurance, price_protection, feed_budget,
                       compare_metric, compare_regional_metric)
from .debt_schedule import (seasonal_schedule_csv, financing_dated_schedule_csv, parse_debt_schedule,
                            apply_debt_schedule, read_debt_schedule)

from .succession import SuccessionShare, SuccessionAllocation, SuccessionReport, succession_scenario
from .portfolio import PortfolioActivity, PortfolioActivityResult, PortfolioRisk, simulate_portfolio_risk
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
    COST_PRODUCTS,
    COST_MARKET_MAP,
    COST_LAYERS,
    COST_UFS,
    ELIGIBLE_PRICE_SOURCES,
    MAX_COST_REPORT_BYTES,
    MAX_SELECTED_COST_BYTES,
    MAX_WORKSHEETS,
    CostLayerReference,
    ConabCostReference,
    CostReportSummary,
    CompatiblePriceMatch,
    CostPriceComparison,
    ReferenceCostScenario,
    parse_cost_report,
    read_cost_report,
    portable_cost_reference,
    portable_cost_reference_json,
    parse_selected_cost,
    read_selected_cost,
    filter_cost_references,
    cost_cohort_key,
    comparable_cost_cohort,
    match_cost_prices,
    compare_cost_to_price,
    compare_costs_to_market,
    reference_cost_scenario,
    cost_comparison_csv,
)

from .study import (StudyReport, CaseResult, PeriodComparison, ModuleComparison, parse_modules_json, read_modules, parse_study_json, read_study, study_json, pack_study, analyze_study, study_report_html, study_template)

from .hedge import HedgeResult, hedge_scenario

from .market import MarketSummary, summarize_market, parse_market_json, market_json, read_market, fetch_cepea_market

from .market_history import normalized_market_csv, read_deral_history, download_ipca, ipca_from_sidra, real_prices, seasonal_profile, b3_contract, download_deral

from .market_intelligence import trade_ratio, slaughter_indicators, normalize_slaughter, SlaughterQuarter, ReturnCorrelation, market_return_correlation
from .price_profile import PriceProfile, historical_price_profiles

__version__ = "0.17.0"
__all__ = ["ExposureEvent", "Reconciliation", "exposure_csv", "reconcile", "parse_reconciliation", "sgs", "SERIES", "Observation", "sidra", "SidraRow", "farm_budget", "loan_payment", "real_return", "compound_return", "productivity", "FarmBudget", "DataSourceError", "RuralCreditMonth", "RuralCreditYear", "RuralCreditCropYear", "rural_credit_year", "rural_credit_crop_year", "credit_csv", "RuralCreditWindow", "read_credit_window", "rural_credit_window", "MAX_CREDIT_CSV_BYTES", "Scenario", "ScenarioResult", "DEFAULT_SCENARIOS", "stress_test", "scenario_html", "FeedlotResult", "DairyResult", "feedlot_budget", "dairy_budget", "ARROBA_CARCASS_KG", "CashFlowRow", "InvestmentResult", "LoanInstallment", "FinancingResult", "evaluate_investment", "compare_investments", "financing_schedule", "investment_csv", "financing_csv", "CashMonth", "LiquidityMonth", "LiquidityReport", "cash_liquidity", "liquidity_stress", "Triangular", "RiskAssumptions", "RiskSummary", "RiskResult", "RiskComparison", "simulate_risk", "compare_risks", "parse_budget_csv", "read_budget_csv", "budget_csv", "budget_template_csv", "liquidity_csv", "RegionalObservation", "RegionalIndicator", "RegionalReport", "REGIONAL_PRODUCTS", "regional_benchmark", "regional_csv", "regional_html", "EconomicBudget", "PartialBudget", "economic_budget", "partial_budget", "straight_line_depreciation", "capital_opportunity_cost", "CostLayers", "Activity", "InternalTransfer", "ActivityResult", "WholeFarmResult", "consolidate_farm", "BalanceSheet", "BalancePosition", "FinancialDiagnosis", "balance_position", "financial_diagnosis", "read_whole_farm", "read_financial_diagnosis", "FieldCapacity", "MachineryComparison", "field_capacity", "compare_machinery", "LandPayment", "LandPaymentResult", "LandUseReport", "compare_land_payments", "PlanActivity", "ResourceLimit", "Allocation", "ResourceUsage", "ResourceShortfall", "FarmPlan", "optimize_farm_plan", "read_farm_plan", "CropCost", "CropSeasonResult", "CropSeasonComparison", "crop_season", "FinishingGain", "DairyCostDetail", "finishing_gain", "dairy_cost_detail", "contractor_hour_equivalent", "SeasonalPayment", "SeasonalCredit", "seasonal_credit", "CreditCashComponent", "IntegratedCropCreditPlan", "crop_cash_budget", "credit_cash_budget", "integrated_crop_credit_plan", "replace_budget_columns", "scheduled_crop_cash_budget", "Component", "PeriodReport", "ProjectReport", "ActivityImpact", "activity_impacts", "apply_activity", "ConabReference", "analyze_project", "parse_project_json", "read_project", "project_json", "project_budget", "parse_agrobr_conab_csv", "read_agrobr_conab_csv", "fetch_agrobr_conab", "conab_reference_csv", "InsuranceScenario", "PriceProtection", "FeedIngredient", "FeedLine", "FeedBudget", "BenchmarkComparison", "yield_insurance", "price_protection", "feed_budget", "compare_metric", "compare_regional_metric", "seasonal_schedule_csv", "financing_dated_schedule_csv", "parse_debt_schedule", "apply_debt_schedule", "read_debt_schedule", "SuccessionShare", "SuccessionAllocation", "SuccessionReport", "succession_scenario", "PortfolioActivity", "PortfolioActivityResult", "PortfolioRisk", "simulate_portfolio_risk", "project_report_html", "integrated_crop_plan_html", "cost_comparison_html", "hedge_report_html", "market_profile_html", "whole_farm_report_html", "financial_diagnosis_report_html", "risk_report_html", "crop_season_report_html", "liquidity_report_html", "machinery_report_html", "investment_report_html", "financing_report_html", "feedlot_report_html", "dairy_report_html", "economics_report_html", "partial_budget_report_html", "leasing_report_html", "planning_report_html", "seasonal_credit_report_html", "insurance_report_html", "feed_budget_report_html", "price_protection_report_html", "reconciliation_report_html", "rural_credit_report_html",
    "COST_PRODUCTS", "COST_MARKET_MAP", "COST_LAYERS", "COST_UFS", "ELIGIBLE_PRICE_SOURCES",
    "MAX_COST_REPORT_BYTES", "MAX_SELECTED_COST_BYTES", "MAX_WORKSHEETS",
    "CostLayerReference", "ConabCostReference", "CostReportSummary",
    "CompatiblePriceMatch", "CostPriceComparison", "ReferenceCostScenario",
    "parse_cost_report", "read_cost_report", "portable_cost_reference",
    "portable_cost_reference_json", "parse_selected_cost", "read_selected_cost",
    "filter_cost_references", "cost_cohort_key", "comparable_cost_cohort",
    "match_cost_prices", "compare_cost_to_price", "compare_costs_to_market",
    "reference_cost_scenario", "cost_comparison_csv", "StudyReport", "CaseResult", "PeriodComparison", "ModuleComparison", "parse_modules_json", "read_modules", "parse_study_json", "read_study", "study_json", "pack_study", "analyze_study", "study_report_html", "study_template", "HedgeResult", "hedge_scenario", "MarketSummary", "summarize_market", "parse_market_json", "market_json", "read_market", "fetch_cepea_market", "normalized_market_csv", "read_deral_history", "download_ipca", "ipca_from_sidra", "real_prices", "seasonal_profile", "b3_contract", "download_deral", "trade_ratio", "slaughter_indicators", "normalize_slaughter", "SlaughterQuarter", "PriceProfile", "historical_price_profiles", "ReturnCorrelation", "market_return_correlation"]
