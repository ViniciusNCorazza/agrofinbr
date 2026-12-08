"""Exact small continuous farm resource-allocation linear programs.

Maximize contribution with nonnegative resource requirements, finite activity
bounds and shared resource capacities. Rational simplex with Bland's rule,
followed by an independent primal/dual certificate. Not a general LP/MIP solver.
"""
from dataclasses import dataclass
from decimal import Decimal, localcontext
from fractions import Fraction
from itertools import islice
from .wholefarm import _code
from .finance import _d

Q = Fraction
ZERO = Q(0)
MAX_ACTIVITIES = 8
MAX_RESOURCES = 8
MAX_PIVOTS = 5000


def _number(v, *, signed=False):
    if isinstance(v,Q):
        # Dataclass reconstruction accepts only the same bounded decimal grid.
        if abs(v)>10**9 or (not signed and v<0) or (v*10**6).denominator!=1:
            raise ValueError("Use bounded decimal inputs with at most six decimal places.")
        return v
    if isinstance(v,bool) or not isinstance(v,(int,float,str,Decimal)) or len(str(v))>64:
        raise ValueError("Use bounded decimal inputs with at most six decimal places.")
    d = _d(v)
    if abs(d)>Decimal("1e9") or (not signed and d<0):
        raise ValueError("Planning input outside supported range.")
    with localcontext() as ctx:
        ctx.prec=40
        if d.quantize(Decimal(".000001"))!=d:
            raise ValueError("Planning inputs support at most six decimal places.")
    # Canonicalizing first prevents enormous Fraction denominators for zero
    # or values with very large insignificant exponents.
    return Q(d.quantize(Decimal(".000001")))


@dataclass(frozen=True)
class ResourceLimit:
    code: str
    capacity: Q

    def __post_init__(self):
        _code(self.code)
        object.__setattr__(self,"capacity",_number(self.capacity))


@dataclass(frozen=True)
class PlanActivity:
    code: str
    contribution_per_unit: Q
    maximum_units: Q
    requirements: tuple[Q,...]
    minimum_units: Q = ZERO

    def __post_init__(self):
        _code(self.code)
        for k in ("maximum_units","minimum_units"):
            object.__setattr__(self,k,_number(getattr(self,k)))
        if self.minimum_units>self.maximum_units:
            raise ValueError("Activity minimum cannot exceed maximum.")
        object.__setattr__(self,"contribution_per_unit",_number(self.contribution_per_unit,signed=True))
        if not isinstance(self.requirements,(tuple,list)) or len(self.requirements)>MAX_RESOURCES:
            raise ValueError("Provide ordered resource requirements.")
        object.__setattr__(self,"requirements",tuple(_number(x) for x in self.requirements))


@dataclass(frozen=True)
class Allocation:
    code: str
    units: Q
    minimum_units: Q
    maximum_units: Q
    contribution: Q
    upper_bound_dual: Q


@dataclass(frozen=True)
class ResourceUsage:
    code: str
    capacity: Q
    used: Q
    remaining: Q
    shadow_value: Q


@dataclass(frozen=True)
class ResourceShortfall:
    code: str
    capacity: Q
    required_at_minimum: Q
    shortfall: Q


@dataclass(frozen=True)
class FarmPlan:
    status: str
    objective_value: Q | None
    certified_upper_bound: Q | None
    allocations: tuple[Allocation,...]
    resources: tuple[ResourceUsage,...]
    shortfalls: tuple[ResourceShortfall,...]
    pivots: int


def _simplex(a,b,c):
    """Solve max c*y, A*y<=b, y>=0, b>=0. Exact tableau, finite bounds."""
    n,m=len(c),len(b)
    table=[list(row)+[Q(int(i==j)) for j in range(m)]+[b[i]] for i,row in enumerate(a)]
    table.append([-v for v in c]+[ZERO]*m+[ZERO])
    basis=list(range(n,n+m))
    pivots=0
    while True:
        entering=next((j for j,v in enumerate(table[-1][:-1]) if v<0),None)
        if entering is None:
            break
        if pivots>=MAX_PIVOTS:
            raise ValueError("Optimization iteration limit reached; no certified plan returned.")
        candidates=[i for i in range(m) if table[i][entering]>0]
        if not candidates:
            raise ArithmeticError("Unexpected unbounded tableau; no certified plan returned.")
        leaving=min(candidates,key=lambda i:(table[i][-1]/table[i][entering],basis[i]))
        pivot=table[leaving][entering]
        row=[v/pivot for v in table[leaving]]
        table[leaving]=row
        for i in range(m+1):
            if i==leaving:
                continue
            factor=table[i][entering]
            if factor:
                table[i]=[v-factor*w for v,w in zip(table[i],row)]
        basis[leaving]=entering
        pivots+=1
    y=[ZERO]*n
    for i,j in enumerate(basis):
        if j<n:
            y[j]=table[i][-1]
    dual=table[-1][n:n+m]
    return y,dual,pivots


def optimize_farm_plan(activities, resources) -> FarmPlan:
    """Return one certified optimum, or explicit minimum-plan infeasibility.

    Inputs are continuous activity quantities (e.g. hectares) and resource
    use per unit, in the order of resources supplied. Contributions are
    marginal BRL per unit on the same period/basis, not gross revenue.
    All resource coefficients are nonnegative, activity maxima finite.
    Minimums are fixed commitments; if they violate capacity there is no
    feasible plan in this restricted model. No fixed-charge, integer,
    rotation, nonlinear yield or intertemporal constraints.
    """
    try:
        acts=tuple(islice(activities,MAX_ACTIVITIES+1))
        res=tuple(islice(resources,MAX_RESOURCES+1))
    except TypeError:
        raise ValueError("Expected activity and resource collections.") from None
    if not 1<=len(acts)<=MAX_ACTIVITIES or not all(isinstance(x,PlanActivity) for x in acts):
        raise ValueError("Provide 1 to 8 PlanActivity records.")
    if not 1<=len(res)<=MAX_RESOURCES or not all(isinstance(x,ResourceLimit) for x in res):
        raise ValueError("Provide 1 to 8 ResourceLimit records.")
    if len({x.code for x in acts})!=len(acts) or len({x.code for x in res})!=len(res):
        raise ValueError("Codes must be unique within activities and resources.")
    if any(len(x.requirements)!=len(res) for x in acts):
        raise ValueError("Each activity requires one coefficient per resource in order.")
    n,r=len(acts),len(res)
    matrix=[[x.requirements[i] for x in acts] for i in range(r)]
    minimum=[x.minimum_units for x in acts]
    c=[x.contribution_per_unit for x in acts]
    base_usage=[sum((v*w for v,w in zip(row,minimum)),ZERO) for row in matrix]
    residual=[limit.capacity-used for limit,used in zip(res,base_usage)]
    shortfalls=tuple(ResourceShortfall(limit.code,limit.capacity,used,-rem)
                     for limit,used,rem in zip(res,base_usage,residual) if rem<0)
    if shortfalls:
        return FarmPlan("infeasible_minimum",None,None,(),(),shortfalls,0)
    a=matrix+[[Q(int(i==j)) for j in range(n)] for i in range(n)]
    b=residual+[x.maximum_units-x.minimum_units for x in acts]
    y,dual,pivots=_simplex(a,b,c)
    # Exact certificate: primal and dual feasible and matching objectives.
    primal=sum((v*w for v,w in zip(c,y)),ZERO)
    bound=sum((v*w for v,w in zip(b,dual)),ZERO)
    if (any(v<0 for v in y) or any(v<0 for v in dual)
            or any(sum((v*w for v,w in zip(row,y)),ZERO)>cap for row,cap in zip(a,b))
            or any(sum((a[i][j]*dual[i] for i in range(len(b))),ZERO)<c[j] for j in range(n))
            or primal!=bound):
        raise ArithmeticError("Optimization certificate failed; no plan returned.")
    x=[v+w for v,w in zip(minimum,y)]
    base=sum((v*w for v,w in zip(c,minimum)),ZERO)
    allocations=tuple(Allocation(t.code,v,t.minimum_units,t.maximum_units,v*t.contribution_per_unit,dual[r+i])
                      for i,(t,v) in enumerate(zip(acts,x)))
    usage=[sum((v*w for v,w in zip(row,x)),ZERO) for row in matrix]
    resources_out=tuple(ResourceUsage(t.code,t.capacity,v,t.capacity-v,dual[i])
                        for i,(t,v) in enumerate(zip(res,usage)))
    return FarmPlan("optimal",base+primal,base+bound,allocations,resources_out,(),pivots)


def read_farm_plan(path):
    """Read a bounded, fixed-schema local JSON file; see farm_io."""
    from .farm_io import _read,_fields
    data=_fields(_read(path),("activities","resources"))
    acts,res=data["activities"],data["resources"]
    if not isinstance(acts,list) or not isinstance(res,list) or not 1<=len(acts)<=MAX_ACTIVITIES or not 1<=len(res)<=MAX_RESOURCES:
        raise ValueError("Invalid planning collections.")
    limits=[ResourceLimit(**_fields(x,("code","capacity"))) for x in res]
    rows=[PlanActivity(**_fields(x,("code","contribution_per_unit","maximum_units","requirements"),
                                  ("minimum_units",))) for x in acts]
    return optimize_farm_plan(rows,limits)
