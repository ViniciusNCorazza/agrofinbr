"""Closed credit windows, with synthetic responses and the public dashboard archive."""
from dataclasses import FrozenInstanceError
from datetime import date
from decimal import Decimal as D, localcontext
import json
from pathlib import Path
import re
import unittest
from unittest.mock import patch

from agrofinbr import credit
from agrofinbr.bcb import Observation
from agrofinbr.http import DataSourceError

HEADER = "month,originations_sgs_20701_brl_million,balance_sgs_20609_brl_million"
PANEL = Path(__file__).resolve().parents[1] / "docs" / "painel.html"


def monthly_csv(rows):
    return HEADER + "\r\n" + "".join(f"{d},{flow},{balance}\r\n" for d, flow, balance in rows)


def synthetic_sgs(alias, start, end, *, timeout):
    code = {"rural_credit_pf_originations": 20701, "rural_credit_pf_balance": 20609}[alias]
    return [Observation(date(year, m, 1), D(year * 100 + m), code, "BRL million")
            for year in range(start.year, end.year + 1) for m in range(1, 13)
            if start <= date(year, m, 1) <= end][::-1]


class CreditWindowTests(unittest.TestCase):
    def setUp(self):
        clock = patch.object(credit, "_today", return_value=date(2026, 12, 1))
        self.today = clock.start()
        self.addCleanup(clock.stop)
        self.rows = [(f"{2024 + i // 12}-{i % 12 + 1:02}", i + 1, (i + 1) * 10) for i in range(24)]

    def test_network_periods_and_first_possible_previous_stock(self):
        with patch.object(credit, "sgs", side_effect=synthetic_sgs) as fetch:
            r = credit.rural_credit_window(2012, 2, timeout=9)
        self.assertEqual([c.args for c in fetch.call_args_list], [
            ("rural_credit_pf_originations", date(2011, 3, 1), date(2012, 2, 29)),
            ("rural_credit_pf_balance", date(2011, 2, 1), date(2012, 2, 29))])
        self.assertTrue(all(c.kwargs == {"timeout": 9} for c in fetch.call_args_list))
        self.assertIsNone(r.previous_originations_brl_million)
        self.assertEqual(r.previous_balance_brl_million, 201102)
        self.assertEqual(r.closing_balance_brl_million, 201202)
        self.assertEqual((r.months[0].month, r.months[-1].month),
                         (date(2011, 3, 1), date(2012, 2, 1)))

    def test_network_compares_two_disjoint_windows_and_requires_complete_data(self):
        with patch.object(credit, "sgs", side_effect=synthetic_sgs) as fetch:
            r = credit.rural_credit_window(2025, 12)
        self.assertEqual([c.args[1:] for c in fetch.call_args_list],
                         [(date(2024, 1, 1), date(2025, 12, 31)), (date(2024, 12, 1), date(2025, 12, 31))])
        self.assertEqual(r.total_originations_brl_million, sum(range(202501, 202513)))
        self.assertEqual(r.previous_originations_brl_million, sum(range(202401, 202413)))
        self.assertEqual(r.previous_balance_brl_million, 202412)
        self.assertEqual(r.closing_balance_brl_million, 202512)
        flows, stocks = [synthetic_sgs(*c.args, **c.kwargs) for c in fetch.call_args_list]
        for pair in ((flows[:-1], stocks), (flows, stocks[:-1]), (flows, stocks + [stocks[-1]])):
            with patch.object(credit, "sgs", side_effect=pair), self.assertRaises(DataSourceError):
                credit.rural_credit_window(2025, 12)

    def test_cutoff_and_types_checked_before_network_or_parse(self):
        with patch.object(credit, "sgs", side_effect=synthetic_sgs) as fetch:
            self.today.return_value = date(2024, 2, 29)
            for year, month in ((2012, 1), (2011, 12), (2024, 2), (2023, 0), (2023, 13),
                                (2023, True), ("2023", 4), (True, 2), (2023, 1.0), (10000, 1)):
                with self.assertRaises(ValueError):
                    credit.rural_credit_window(year, month)
                with self.assertRaises(ValueError):
                    credit.read_credit_window(monthly_csv(self.rows), year, month)
            fetch.assert_not_called()
            self.today.return_value = date(2024, 3, 1)
            self.assertEqual(len(credit.rural_credit_window(2024, 2).months), 12)

    def test_offline_missing_previous_flow_does_not_remove_available_balance(self):
        with patch.object(credit, "sgs") as fetch:
            for size in range(12, 25):
                r = credit.read_credit_window("\ufeff" + monthly_csv(self.rows[-size:]), 2025, 12)
                self.assertEqual((r.end_year, r.end_month), (2025, 12))
                self.assertEqual(r.total_originations_brl_million, sum(range(13, 25)))
                self.assertEqual(r.closing_balance_brl_million, 240)
                self.assertEqual(r.previous_balance_brl_million, 120 if size > 12 else None)
                self.assertEqual(r.previous_originations_brl_million, 78 if size == 24 else None)
            csv = credit.credit_csv(r)
            self.assertEqual(csv.splitlines()[1], "2025-01-01,13,130")
            self.assertEqual(len(csv.splitlines()), 13)
            again = credit.read_credit_window(csv, 2025, 12)
            self.assertEqual(again.months, r.months)
            self.assertIsNone(again.previous_originations_brl_million)
            self.assertIsNone(again.previous_balance_brl_million)
            with self.assertRaises(FrozenInstanceError):
                again.end_month = 1
            fetch.assert_not_called()

    def test_decimal_limits_and_zero_observations(self):
        largest = "9" * 26 + "." + "9" * 12
        text = monthly_csv((d, largest if i >= 12 else "0", "0") for i, (d, _, _) in enumerate(self.rows))
        with localcontext() as ctx:
            ctx.prec = 3
            r = credit.read_credit_window(text, 2025, 12)
        self.assertEqual(r.total_originations_brl_million, D("11" + "9"*26 + "." + "9"*10 + "88"))
        self.assertEqual(r.previous_originations_brl_million, D(0))
        self.assertEqual(r.previous_balance_brl_million, D(0))

    def test_reject_malformed_or_discontinuous_csv_even_outside_selection(self):
        text = monthly_csv(self.rows)
        bad = [None, text.encode(), "x" * (credit.MAX_CREDIT_CSV_BYTES + 1), text + "\n",
               text.replace("20701", "20609"), text.replace("brl_million", "brl"),
               text.replace("\r\n", "\r"), text + '"', text[:-10], monthly_csv(self.rows[::-1]),
               monthly_csv(self.rows[:1] + self.rows[2:]), monthly_csv(self.rows + [self.rows[-1]]),
               monthly_csv(self.rows + [("2026-01", "", 1)]), monthly_csv(self.rows[-11:])]
        for date_text in ("2024-00", "2024-1", "2024-01-02", "2024-13", "2024-02", "2023-12"):
            bad.append(text.replace("2024-01", date_text))
        for value in ("", "1e10", "NaN", "+1", "-1", "1.00 ", "2,3", "0." + "1" * 13, "1" * 27):
            bad.append(text.replace("2024-01,1,10", f"2024-01,{value},10"))
            bad.append(text.replace("2024-01,1,10", f"2024-01,1,{value}"))
        for i, item in enumerate(bad):
            with self.subTest(case=i), self.assertRaises(ValueError):
                credit.read_credit_window(item, 2025, 12)

    def test_row_limit_and_trailing_month_are_checked_even_after_selected_year(self):
        self.today.return_value = date(2125, 2, 1)
        rows = [(f"{2024 + i // 12}-{i % 12 + 1:02}", 1, 4) for i in range(1201)]
        report = credit.read_credit_window(monthly_csv(rows[:-1]), 2024, 12)
        self.assertEqual(report.total_originations_brl_million, 12)
        with self.assertRaisesRegex(ValueError, "too many months"):
            credit.read_credit_window(monthly_csv(rows), 2024, 12)
        with self.assertRaises(ValueError):
            credit.read_credit_window(monthly_csv([*self.rows, ("2026-01", "", 1)]), 2024, 12)

    @unittest.skipUnless(PANEL.is_file(), "Requires the dashboard")
    def test_all_dashboard_windows_with_and_without_early_balances(self):
        page = PANEL.read_text(encoding="utf-8")
        early, common = [json.loads(re.search(r"^const " + k + "=(.*);$", page, re.M)[1])
                         for k in ("CREDIT_EARLY", "CREDIT")]
        all_rows = [(d, "", n) for d, n in early] + common
        self.assertEqual((len(all_rows), len(common)), (237, 189))
        for rows in (common, all_rows):
            text = monthly_csv(rows)
            for i in range(11, len(common)):
                end = common[i][0]
                r = credit.read_credit_window(text, int(end[:4]), int(end[5:]))
                self.assertEqual(r.total_originations_brl_million, sum(line[1] for line in common[i-11:i+1]))
                self.assertEqual(r.closing_balance_brl_million, common[i][2])
                self.assertEqual(r.previous_originations_brl_million,
                                 sum(line[1] for line in common[i-23:i-11]) if i >= 23 else None)
                self.assertEqual(r.previous_balance_brl_million,
                                 common[i-12][2] if i >= 12 else (65622 if rows is all_rows else None))
        self.assertEqual((r.total_originations_brl_million, r.previous_originations_brl_million,
                          r.closing_balance_brl_million, r.previous_balance_brl_million),
                         (193830, 232756, 546591, 556061))
        with self.assertRaises(ValueError):
            credit.read_credit_window(text.replace("2007-03,,", "2007-03,0,"), 2026, 10)
