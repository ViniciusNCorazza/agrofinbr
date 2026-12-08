"""Brazilian public data and farm financial calculations."""
from .bcb import sgs, SERIES, Observation
from .sidra import sidra, SidraRow
from .finance import farm_budget, loan_payment, real_return, compound_return, productivity, FarmBudget
from .http import DataSourceError

from .credit import RuralCreditMonth, RuralCreditYear, rural_credit_year, credit_csv

__version__ = "0.2.0"
__all__ = ["sgs", "SERIES", "Observation", "sidra", "SidraRow", "farm_budget", "loan_payment", "real_return", "compound_return", "productivity", "FarmBudget", "DataSourceError", "RuralCreditMonth", "RuralCreditYear", "rural_credit_year", "credit_csv"]
