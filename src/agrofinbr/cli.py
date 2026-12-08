"""Command line with machine-readable JSON output."""
import argparse
from dataclasses import asdict
import json
import sys
from . import sgs, sidra, farm_budget, loan_payment, DataSourceError, rural_credit_year, credit_csv, stress_test, scenario_html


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
    credit = sub.add_parser("credit-year", help="Annual directed rural credit to individuals (BCB)")
    credit.add_argument("year", type=int)
    credit.add_argument("--csv", action="store_true", help="Write monthly observations as CSV")
    stress = sub.add_parser("stress", help="Illustrative farm budget stress scenarios")
    for x in ("quantity", "price", "variable_cost_per_unit", "fixed_cost"):
        stress.add_argument(x)
    stress.add_argument("--html", action="store_true", help="Write a self-contained HTML report")
    args = parser.parse_args(argv)
    try:
        if args.command == "sgs":
            result = [asdict(x) for x in sgs(args.series, args.start, args.end)]
        elif args.command == "sidra":
            result = [asdict(x) for x in sidra(args.path)]
        elif args.command == "budget":
            result = asdict(farm_budget(args.quantity, args.price, args.variable_cost_per_unit, args.fixed_cost))
        elif args.command == "credit-year":
            report = rural_credit_year(args.year)
            if args.csv:
                sys.stdout.write(credit_csv(report))
                return 0
            result = asdict(report)
        elif args.command == "stress":
            rows = stress_test(args.quantity, args.price, args.variable_cost_per_unit, args.fixed_cost)
            if args.html:
                sys.stdout.write(scenario_html(rows))
                return 0
            result = [asdict(row) for row in rows]
        else:
            result = {"monthly_payment": loan_payment(args.principal, args.monthly_rate_pct, args.months)}
    except (DataSourceError, ValueError, ArithmeticError) as exc:
        print(str(exc), file=sys.stderr)
        return 1
    print(json.dumps(result, ensure_ascii=False, indent=2, default=str))
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
