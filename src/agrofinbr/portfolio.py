"""Exploratory multi-activity operating-result risk with explicit shared shocks."""
from array import array
from dataclasses import dataclass
from itertools import islice
from math import fsum
from fractions import Fraction
from .risk import (Triangular, RiskAssumptions, RiskSummary, _Generator,
                   _fixed_budget, _number, _outcome, _sample_count, _summary)
from .wholefarm import _code

MAX_ACTIVITIES = 20


@dataclass(frozen=True)
class PortfolioActivity:
    code: str
    assumptions: RiskAssumptions
    common_shock_weight: float = 0.0

    def __post_init__(self):
        _code(self.code)
        if not isinstance(self.assumptions, RiskAssumptions):
            raise ValueError("Expected RiskAssumptions.")
        object.__setattr__(self, "common_shock_weight",
                           _number(self.common_shock_weight, 0, 1))


@dataclass(frozen=True)
class PortfolioActivityResult:
    activity: PortfolioActivity
    summary: RiskSummary


@dataclass(frozen=True)
class PortfolioRisk:
    samples: int
    seed: int
    generator: str
    shared_cost: Triangular
    target_result: float
    summary: RiskSummary
    fraction_below_target: float
    fraction_any_activity_negative: float
    activities: tuple[PortfolioActivityResult, ...]


def simulate_portfolio_risk(activities, *, shared_cost=None, target_result=0,
                            samples=10000, seed=42) -> PortfolioRisk:
    """Simulate the sum of concurrent activities in a common period/currency.

    Each activity independently selects shared versus private uniform ranks
    with its stated common_shock_weight. The same vector of five ranks is
    available to all activities in a draw. Weight zero means private draws;
    weight one means fully shared ranks, not necessarily identical outcomes.
    Existing within-activity price/quantity coupling is preserved. Weights
    are assumptions, not Pearson correlations or estimated climate risk.
    Shared cost is independent and deducted once; activity costs must exclude
    that amount and any internal transfers. No debt, cash timing, default
    probability or portfolio advice is inferred. Input order is part of the
    reproducibility contract; the algorithm is bounded to 20 activities.
    """
    try:
        items = tuple(islice(activities, MAX_ACTIVITIES + 1))
    except TypeError:
        raise ValueError("Expected PortfolioActivity records.") from None
    if not 1 <= len(items) <= MAX_ACTIVITIES or not all(isinstance(a, PortfolioActivity) for a in items):
        raise ValueError("Provide 1 to 20 PortfolioActivity records.")
    if len({a.code for a in items}) != len(items):
        raise ValueError("Activity codes must be unique.")
    if shared_cost is None:
        shared_cost = Triangular(0, 0, 0)
    if not isinstance(shared_cost, Triangular):
        raise ValueError("Shared cost must be a Triangular distribution.")
    target = _number(target_result, -1e27, 1e27)
    n, rng = _sample_count(samples), _Generator(seed)
    # Store binary64 outcomes densely, rather than one Python float object
    # per activity per draw. Keep the generator order, sums and summary
    # algorithm unchanged; sorted() materializes only one series at a time.
    outcomes = [array("d") for _ in items]
    portfolio = array("d")
    any_negative = below = 0
    exact = [_fixed_budget(a.assumptions) for a in items]
    fixed = [float(v) if v is not None else None for v in exact]
    deterministic = shared_cost.low == shared_cost.high and None not in exact
    if deterministic:
        amount = sum(exact) - Fraction(str(shared_cost.low))
        for values, v in zip(outcomes, fixed):
            values.append(v)
        portfolio.append(float(amount))
        any_negative = n if any(v < 0 for v in exact) else 0
        below = n if amount < Fraction(str(target)) else 0
    for _ in range(0 if deterministic else n):
        common = tuple(rng.next() for _ in range(5))
        row = []
        for a, values, constant in zip(items, outcomes, fixed):
            ranks = common if rng.next() < a.common_shock_weight else tuple(rng.next() for _ in range(5))
            result = _outcome(a.assumptions, ranks) if constant is None else constant
            values.append(result)
            row.append(result)
        net = fsum(row) - shared_cost._at(rng.next())
        portfolio.append(net)
        any_negative += any(x < 0 for x in row)
        below += net < target
    return PortfolioRisk(n, seed, "xorshift32-portfolio-v1", shared_cost, target,
                         _summary(portfolio), below/n, any_negative/n,
                         tuple(PortfolioActivityResult(a, _summary(v)) for a, v in zip(items, outcomes)))
