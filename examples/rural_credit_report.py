"""Fetch one complete historic year; no data is bundled or fabricated."""
import argparse
from agrofinbr import rural_credit_year, credit_csv


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("year", type=int)
    args = parser.parse_args()
    report = rural_credit_year(args.year)
    print(f"Novas concessoes: R$ {report.total_originations_brl_million:,.2f} milhoes")
    print(f"Saldo em dezembro: R$ {report.year_end_balance_brl_million:,.2f} milhoes")
    print(credit_csv(report), end="")


if __name__ == "__main__":
    main()
