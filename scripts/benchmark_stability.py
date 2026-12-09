"""Reproducible local synthetic workloads, never live or private data.

Run with PYTHONPATH=src python scripts/benchmark_stability.py.
Times are medians of three untraced runs. Python allocation peaks are
measured separately; tracemalloc is not process RSS or browser memory.
No machine-dependent thresholds; compare identical hardware and inputs.
"""
import gc
import json
import platform
import statistics
import time
import tracemalloc
from datetime import date, timedelta

from agrofinbr.market import SCHEMA, market_json, parse_market_json, summarize_market
from agrofinbr.project import SCHEMA as PROJECT_SCHEMA, analyze_project, project_json, parse_project_json
from agrofinbr.risk import Triangular, RiskAssumptions
from agrofinbr.portfolio import PortfolioActivity, simulate_portfolio_risk
from agrofinbr.seasonal_credit import seasonal_credit


def measure(label, operation):
    times = []
    for _ in range(3):
        gc.collect()
        start = time.perf_counter()
        result = operation()
        times.append(time.perf_counter() - start)
        del result
    gc.collect()
    tracemalloc.start()
    try:
        result = operation()
        _, peak = tracemalloc.get_traced_memory()
    finally:
        tracemalloc.stop()
    del result
    return {"workload": label, "median_ms": round(statistics.median(times)*1000, 2),
            "python_peak_mib": round(peak/(1024**2), 3)}


def main():
    start = date(1995, 1, 1)
    dates = [(start+timedelta(days=i)).isoformat() for i in range(10000)]
    market = [SCHEMA, [["soja", f"PR {i}", "BRL/sc60kg", "producer", "daily", "local",
                        [[day,str(i+1)] for day in reversed(dates)]] for i in range(3)]]
    cutoff = "2026-12-08"
    market_text = market_json(market, as_of=cutoff)
    project = [PROJECT_SCHEMA, [[f"{y}-01","0.00","0.00","-20.00","15.00",
        [[f"activity_{i}","activity",[["1000.00","1200.00","0.00","0.00","0.00","0.00"]
         for _ in range(12)],""] for i in range(16)]] for y in range(2020,2026)], []]
    project_text = project_json(project)
    assumptions = RiskAssumptions(Triangular(50,100,150),Triangular(50,100,150),
                                  Triangular(20,30,50),Triangular(1000,2000,3000))
    activities = [PortfolioActivity(f"activity_{i}",assumptions,0.5) for i in range(20)]
    workloads = [
        ("market_parse_validate_30000", lambda: parse_market_json(market_text,as_of=cutoff)),
        ("market_summary_30000", lambda: summarize_market(market,as_of=cutoff)),
        ("project_parse_validate_6x16x12", lambda: parse_project_json(project_text)),
        ("project_analysis_6x16x12", lambda: analyze_project(project)),
        ("portfolio_20x10000", lambda: simulate_portfolio_risk(activities,samples=10000,seed=42)),
        ("portfolio_20x50000", lambda: simulate_portfolio_risk(activities,samples=50000,seed=42)),
        ("seasonal_credit_600_month_horizon", lambda: seasonal_credit(100000,12,60,12,46)),
    ]
    print(json.dumps({"python":platform.python_version(),"platform":platform.platform(),
                      "market_bytes":len(market_text.encode("utf-8")),
                      "project_bytes":len(project_text.encode("utf-8"))}))
    for label, operation in workloads:
        print(json.dumps(measure(label,operation)),flush=True)


if __name__ == "__main__":
    main()
