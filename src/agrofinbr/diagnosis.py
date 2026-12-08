"""Simplified annual farm balance-sheet and income ratios.

Ratios are descriptive, not a lending score. All balances use a consistent
valuation basis, entity, currency and annual period. No automatic asset
valuation, tax adjustments, or unrealized gains are inferred.
"""
from dataclasses import dataclass
from decimal import Decimal, localcontext
from .wholefarm import _money

D = Decimal


@dataclass(frozen=True)
class BalanceSheet:
    current_assets: Decimal
    noncurrent_assets: Decimal
    current_liabilities: Decimal
    noncurrent_liabilities: Decimal

    def __post_init__(self):
        for k in ("current_assets", "noncurrent_assets", "current_liabilities", "noncurrent_liabilities"):
            object.__setattr__(self, k, _money(getattr(self, k)))


@dataclass(frozen=True)
class BalancePosition:
    balances: BalanceSheet
    assets: Decimal
    liabilities: Decimal
    equity: Decimal
    working_capital: Decimal
    current_ratio: Decimal | None
    debt_to_assets_pct: Decimal | None
    equity_to_assets_pct: Decimal | None
    debt_to_equity_pct: Decimal | None


def _ratio(n, d, scale=D(1)):
    return n * scale / d if d > 0 else None


def balance_position(sheet: BalanceSheet) -> BalancePosition:
    if not isinstance(sheet, BalanceSheet):
        raise ValueError("Expected BalanceSheet.")
    with localcontext() as ctx:
        ctx.prec = 40
        a = sheet.current_assets + sheet.noncurrent_assets
        l = sheet.current_liabilities + sheet.noncurrent_liabilities
        e = a-l
        return BalancePosition(sheet, a, l, e, sheet.current_assets-sheet.current_liabilities,
                               _ratio(sheet.current_assets, sheet.current_liabilities),
                               _ratio(l,a,D(100)), _ratio(e,a,D(100)),
                               _ratio(l,e,D(100)))


@dataclass(frozen=True)
class FinancialDiagnosis:
    opening: BalancePosition
    closing: BalancePosition
    gross_revenue: Decimal
    net_farm_income: Decimal
    interest_expense: Decimal
    unpaid_labor_management: Decimal
    average_assets: Decimal
    average_equity: Decimal
    return_to_assets: Decimal
    return_to_equity: Decimal
    return_on_assets_pct: Decimal | None
    return_on_equity_pct: Decimal | None
    operating_profit_margin_pct: Decimal | None
    net_farm_income_margin_pct: Decimal | None
    asset_turnover: Decimal | None
    working_capital_to_revenue_pct: Decimal | None


def financial_diagnosis(opening: BalanceSheet, closing: BalanceSheet, *,
                        gross_revenue, net_farm_income, interest_expense=0,
                        unpaid_labor_management=0) -> FinancialDiagnosis:
    """Annual income-based ratios, excluding unrealized capital gains.

    Net farm income is accrual-adjusted farm profit before income tax, after
    interest expense, excluding non-farm income, owner distributions and
    unrealized capital gains. Supply unpaid labor/management only if not
    deducted from that income. Do not substitute COE margin, cash balance,
    or economic profit (which already includes opportunity costs).
    """
    o, c = balance_position(opening), balance_position(closing)
    revenue = _money(gross_revenue)
    income = _money(net_farm_income, signed=True)
    interest = _money(interest_expense)
    labor = _money(unpaid_labor_management)
    with localcontext() as ctx:
        ctx.prec = 40
        assets = (o.assets+c.assets)/2
        equity = (o.equity+c.equity)/2
        equity_return = income-labor
        asset_return = equity_return+interest
        return FinancialDiagnosis(
            o,c,revenue,income,interest,labor,assets,equity,asset_return,equity_return,
            _ratio(asset_return,assets,D(100)),
            _ratio(equity_return,equity,D(100)) if min(o.equity,c.equity)>0 else None,
            _ratio(asset_return,revenue,D(100)),
            _ratio(income,revenue,D(100)),
            _ratio(revenue,assets),
            _ratio(c.working_capital,revenue,D(100)))
