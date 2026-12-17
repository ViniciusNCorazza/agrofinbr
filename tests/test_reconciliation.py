"""Synthetic contract, hedge and cash oracles, independent of the browser."""
from contextlib import redirect_stdout
from copy import deepcopy
from decimal import Decimal as D, localcontext
from io import StringIO
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from agrofinbr import parse_budget_csv, parse_reconciliation, reconcile
from agrofinbr.cli import main
from agrofinbr.hedge import hedge_scenario
from agrofinbr.reconciliation import FUTURES, UNITS


def example():
    def component(code, scope="activity"):
        return [code, scope, [["0.00"]*6 for _ in range(12)], ""]
    crop, silage, dairy, loan = component("crop"), component("silage"), component("milk"), component("loan", "credit")
    crop[2][5][0] = "900000.00"
    for i in range(5):
        crop[2][i][1] = "100000.00"
    loan[2][0][5], loan[2][-1][4] = "350000.00", "392000.00"
    for row in dairy[2]:
        row[:2] = ["80000.00", "50000.00"]
    silage[2][0][0], dairy[2][0][1] = "4000.00", "54000.00"
    base = ["agrofinbr-project-v2", [["2026-07", "3000.00", "1000.00", "0.00", "0.00",
                                      [crop, silage, dairy, loan]]], []]
    sale = ["sale", "crop", "2026-12", "lot", "milho_sc60", "15000.00", "6000.00",
            "68.00", "2027-01", "60.00", "2026-12",
            ["20", "60.00", "65.00", "20.00", "2026-12", [["2026-11", "-60000.00"]]]]
    return ["agrofinbr-reconciliation-v1", base, "2026-07",
            [sale, ["internal", "silage", "2026-07", "milk", "4000.00"]]]


class ReconciliationTests(unittest.TestCase):
    def test_physical_units_preserved_without_conversion(self):
        self.assertEqual(len(set(UNITS)), 70)
        self.assertEqual(FUTURES, {"milho_sc60": "CCM", "boi_arroba": "BGI"})
        for unit in UNITS:
            with self.subTest(unit=unit):
                data = example()
                sale = data[3][0]
                sale[4] = unit
                if unit not in FUTURES:
                    with self.assertRaisesRegex(ValueError, "Unsupported"):
                        reconcile(data)
                sale[-1] = []
                report = parse_reconciliation(json.dumps(data))
                self.assertEqual(report.entries[0], sale)
                self.assertEqual(report.removed_sales[5], 900000)
                self.assertEqual(report.fixed[6], 408000)
                self.assertEqual(report.spot[5], 540000)
                self.assertEqual(report.reconciled.closing_cash, 769000)
                self.assertEqual(report.without_futures, report.reconciled)

    def test_unknown_sales_units_are_rejected_without_futures(self):
        for unit in ("arroz_sc60", "mamona_sc50", "laranja_kg", "algodao_pluma_kg",
                     "milho_verde_sc60", "unknown_kg", "", None, ["kg"]):
            data = example()
            data[3][0][4] = unit
            data[3][0][-1] = []
            with self.subTest(unit=unit), self.assertRaisesRegex(ValueError, "invalid unit"):
                parse_reconciliation(json.dumps(data))

    def test_dated_settlement_and_cash_oracle(self):
        data = example()
        before = deepcopy(data)
        with localcontext() as ctx:
            ctx.prec = 5
            r = reconcile(data)
        self.assertEqual(data, before)
        self.assertEqual(r.original.closing_cash, 721000)
        self.assertEqual(r.without_futures.closing_cash, 769000)
        self.assertEqual(r.without_futures.maximum_reserve_shortfall, 0)
        # 9000 bags × (60 − 65) less 20 fees of R$20. Earlier loss
        # of 60000 means the FINAL leg must be positive, not another loss.
        self.assertEqual(r.adjustments[4:6], (-60000, 14600))
        self.assertEqual(r.reconciled.maximum_reserve_shortfall, 58000)
        self.assertEqual(r.reconciled.minimum_cash_month, 5)
        self.assertEqual([m.closing_cash for m in r.reconciled.rows],
                         [283000, 213000, 143000, 73000, -57000, 527600,
                          965600, 995600, 1025600, 1055600, 1085600, 723600])
        self.assertEqual(r.reconciled.debt_service, r.original.debt_service)
        data[3][0][-1][-1] = []
        later = reconcile(data).reconciled
        self.assertEqual(later.closing_cash, r.reconciled.closing_cash)
        self.assertEqual(later.maximum_reserve_shortfall, 0)

    def test_bgi_matches_hedge_including_fee(self):
        data = example()
        data[3][0][4:] = ["boi_arroba", "660.00", "0.00", "", "", "240.00", "2026-12",
                          ["2", "300.00", "250.00", "20.00", "2026-12",
                           [["2026-07", "10000.00"], ["2026-08", "-100.00"]]]]
        hedge = hedge_scenario("BGI", "sell", 660, 660, 660, 100, 0, 300, 250,
                               -10, 290, 8, 20, 20, 3000, 40, 50000)
        report = reconcile(data)
        self.assertEqual(sum(report.adjustments), hedge.futures_adjustment)
        self.assertEqual(sum(report.spot)+sum(report.adjustments), hedge.futures_result)

    def test_internal_elimination_is_symmetric_and_bounded(self):
        data = example()
        data[3].pop(0)
        r = reconcile(data)
        self.assertEqual(r.original.receipts-r.reconciled.receipts, 4000)
        self.assertEqual(r.original.operating_costs-r.reconciled.operating_costs, 4000)
        self.assertEqual([x.closing_cash for x in r.original.rows],
                         [x.closing_cash for x in r.reconciled.rows])
        data[3].append(["internal", "crop", "2026-07", "milk", "50001.00"])
        data[1][1][0][5][0][2][0][0] = "50001.00"
        with self.assertRaises(ValueError):
            reconcile(data)

    def test_round_each_tranche_separately(self):
        data = example()
        data[3][0][4:] = ["kg", "1.00", "0.50", "0.01", "2026-12", "0.01", "2026-12", []]
        r = reconcile(data)
        self.assertEqual(r.fixed[5]+r.spot[5], D("0.02"))

    def test_reject_overlap_dates_instruments_and_overflow(self):
        for index, bad in [(1, "loan"), (2, "2026-06"), (3, "Lote"), (4, "soja_sc60"),
                           (5, "14999.99"), (6, "15000.01"), (8, "2027-07"), (9, "1e2"),
                           (10, "2027-13"), (7, "1000000000000.00")]:
            data = example()
            data[3][0][index] = bad
            with self.subTest(index=index), self.assertRaises(ValueError):
                reconcile(data)
        for index, bad in [(0, "1.0"), (0, "0"), (1, "0.00"), (3, "-1.00"),
                           (5, [["2026-12", "1.00"]]), (5, [["2026-10", "1.00"]]*2),
                           (5, [["2026-09", "0.00"]]), (5, [["2026-06", "1.00"]])]:
            data = example()
            data[3][0][-1][index] = bad
            with self.subTest(value=bad), self.assertRaises(ValueError):
                reconcile(data)
        for change in ("source", "lot", "settlement"):
            data = example()
            line = deepcopy(data[3][0])
            if change != "source":
                line[1] = "milk"
            if change != "lot":
                line[3] = "second"
            if change != "settlement":
                line[-1] = []
            data[3].append(line)
            with self.assertRaises(ValueError):
                reconcile(data)

    def test_local_format_and_cli(self):
        for text in ("{}", "[]", "[1]", '["x",null]', "["*5000, " "*262145):
            with self.assertRaises(ValueError):
                parse_reconciliation(text)
        with TemporaryDirectory() as folder:
            path = Path(folder)/"test.json"
            path.write_text(json.dumps(example()), encoding="utf8")
            with redirect_stdout(StringIO()) as stream:
                self.assertEqual(main(["reconcile", str(path), "--csv"]), 0)
            rows = parse_budget_csv(stream.getvalue())
            self.assertEqual(rows[4].operating_costs, 100000 + 50000 + 60000)
            self.assertEqual(rows[5].receipts, 634600)
