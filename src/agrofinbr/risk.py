"""Bounded, reproducible Monte Carlo analysis of single-activity budgets.

This is an exploratory model, not a calibrated forecast or lending score.
The triangular distributions and dependence are explicit user assumptions.
The generator is for simulation only, never cryptographic purposes.
"""
from dataclasses import dataclass
from fractions import Fraction
from math import sqrt, fsum, isfinite
from typing import Iterable

MAX_SAMPLES = 50_000
MAX_VALUE = 1e12
MASK = (1 << 32) - 1


def _number(value, low, high):
    if isinstance(value, bool):
        raise ValueError("Expected a finite number.")
    try:
        result = float(value)
    except (TypeError, ValueError, OverflowError):
        raise ValueError("Expected a finite number.") from None
    if not isfinite(result) or not low <= result <= high:
        raise ValueError("Value outside supported range.")
    return result


@dataclass(frozen=True)
class Triangular:
    low: float
    mode: float
    high: float

    def __post_init__(self):
        a, m, b = (_number(v, 0, MAX_VALUE) for v in (self.low, self.mode, self.high))
        if not a <= m <= b:
            raise ValueError("Triangular assumptions must satisfy low <= mode <= high.")
        object.__setattr__(self, "low", a)
        object.__setattr__(self, "mode", m)
        object.__setattr__(self, "high", b)

    def _at(self, u):
        a, m, b = self.low, self.mode, self.high
        if a == b:
            return a
        if u < (m - a) / (b - a):
            return a + sqrt(u * (b - a) * (m - a))
        return b - sqrt((1 - u) * (b - a) * (b - m))


@dataclass(frozen=True)
class RiskAssumptions:
    quantity: Triangular
    price: Triangular
    variable_cost: Triangular
    fixed_cost: Triangular
    price_quantity_coupling: float = 0.0

    def __post_init__(self):
        if not all(isinstance(v, Triangular) for v in
                   (self.quantity, self.price, self.variable_cost, self.fixed_cost)):
            raise ValueError("Each input must be a Triangular distribution.")
        object.__setattr__(self, "price_quantity_coupling",
                           _number(self.price_quantity_coupling, -1, 1))


class _Generator:
    """Versioned 32-bit xorshift; same draw order in Python and JavaScript."""

    def __init__(self, seed):
        if isinstance(seed, bool) or not isinstance(seed, int) or not 1 <= seed <= MASK:
            raise ValueError("Seed must be an integer from 1 to 4294967295.")
        self.state = seed

    def next(self):
        x = self.state
        x ^= (x << 13) & MASK
        x ^= x >> 17
        x ^= (x << 5) & MASK
        self.state = x & MASK
        return self.state / (1 << 32)


@dataclass(frozen=True)
class RiskSummary:
    minimum: float
    p05: float
    median: float
    p95: float
    maximum: float
    mean: float
    sample_stddev: float
    mean_mcse: float
    lower_5pct_mean: float
    fraction_negative: float
    fraction_zero: float
    fraction_positive: float


@dataclass(frozen=True)
class RiskResult:
    assumptions: RiskAssumptions
    samples: int
    seed: int
    generator: str
    summary: RiskSummary


@dataclass(frozen=True)
class RiskComparison:
    project_a: RiskResult
    project_b: RiskResult
    difference_b_minus_a: RiskSummary


def _sample_count(samples):
    if isinstance(samples, bool) or not isinstance(samples, int) or not 100 <= samples <= MAX_SAMPLES:
        raise ValueError("Sample count must be an integer from 100 to 50000.")
    return samples


def _quantile(ordered, p):
    pos = (len(ordered) - 1) * p
    i = int(pos)
    if i == len(ordered) - 1:
        return ordered[i]
    return ordered[i] + (ordered[i + 1] - ordered[i]) * (pos - i)


def _summary(values: Iterable[float]):
    ordered = sorted(values)
    n = len(ordered)
    if ordered[0] == ordered[-1]:
        x = ordered[0]
        return RiskSummary(x, x, x, x, x, x, 0., 0., x, float(x < 0), float(x == 0), float(x > 0))
    mean = fsum(ordered) / n
    sd = sqrt(fsum((v - mean) ** 2 for v in ordered) / (n - 1))
    k = (n + 19) // 20
    negative = sum(v < 0 for v in ordered)
    zero = sum(v == 0 for v in ordered)
    return RiskSummary(ordered[0], _quantile(ordered, .05), _quantile(ordered, .5),
                       _quantile(ordered, .95), ordered[-1], mean, sd, sd / sqrt(n),
                       fsum(ordered[:k]) / k, negative / n, zero / n,
                       (n - negative - zero) / n)


def _fixed_budget(a):
    """Exact decimal budget when none of the inputs is random.

    Work with the shortest decimal representation of each validated
    binary64 input. No tolerance around zero and no rounding to cents.
    """
    inputs = (a.quantity, a.price, a.variable_cost, a.fixed_cost)
    if any(x.low != x.high for x in inputs):
        return None
    q, p, v, f = (Fraction(str(x.low)) for x in inputs)
    return q * (p - v) - f


def _outcome(a, uniforms):
    uq, up, uchoice, uv, uf = uniforms
    coupling = a.price_quantity_coupling
    # A mixture of shared (or reversed) ranks and independent ranks. It
    # preserves the price/quantity marginals without estimating Pearson r.
    if uchoice < abs(coupling):
        up = uq if coupling > 0 else 1 - uq
    q = a.quantity._at(uq)
    p = a.price._at(up)
    v = a.variable_cost._at(uv)
    f = a.fixed_cost._at(uf)
    return q * (p - v) - f


def simulate_risk(assumptions: RiskAssumptions, *, samples=10000, seed=42) -> RiskResult:
    """Return empirical operating-result quantiles and downside summaries.

    The values are conditional on the input distributions, not unconditional
    probabilities. This numerical model uses binary floating point.
    """
    if not isinstance(assumptions, RiskAssumptions):
        raise ValueError("Expected RiskAssumptions.")
    n, rng = _sample_count(samples), _Generator(seed)
    fixed = _fixed_budget(assumptions)
    values = ([float(fixed)] if fixed is not None else
              [_outcome(assumptions, tuple(rng.next() for _ in range(5))) for _ in range(n)])
    return RiskResult(assumptions, n, seed, "xorshift32-v1", _summary(values))


def compare_risks(project_a: RiskAssumptions, project_b: RiskAssumptions,
                  *, samples=10000, seed=42) -> RiskComparison:
    """Paired sensitivity experiment with shared underlying uniform draws.

    Both projects use the same simulated ranks for corresponding inputs.
    The resulting difference assumes shared shocks; this is not an
    empirically estimated dependence between projects. Compare activities
    with the same time horizon, currency and decision scope.
    """
    if not all(isinstance(x, RiskAssumptions) for x in (project_a, project_b)):
        raise ValueError("Expected two RiskAssumptions objects.")
    n, rng = _sample_count(samples), _Generator(seed)
    a, b, differences = [], [], []
    left, right = _fixed_budget(project_a), _fixed_budget(project_b)
    if left is not None and right is not None:
        a, b, differences = [float(left)], [float(right)], [float(right - left)]
    else:
        left = None if left is None else float(left)
        right = None if right is None else float(right)
        for _ in range(n):
            u = tuple(rng.next() for _ in range(5))
            av = _outcome(project_a, u) if left is None else left
            bv = _outcome(project_b, u) if right is None else right
            a.append(av)
            b.append(bv)
            differences.append(bv - av)
    return RiskComparison(RiskResult(project_a, n, seed, "xorshift32-v1", _summary(a)),
                          RiskResult(project_b, n, seed, "xorshift32-v1", _summary(b)),
                          _summary(differences))
