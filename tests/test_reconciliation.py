"""Synthetic contract, hedge and cash oracles, independent of the browser."""
from contextlib import redirect_stderr, redirect_stdout
from copy import deepcopy
from dataclasses import FrozenInstanceError, replace
from decimal import Decimal as D, localcontext
from io import StringIO
import json
import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest

from agrofinbr import (ExposureEvent, Reconciliation, exposure_csv, parse_budget_csv,
                       parse_reconciliation, price_protection, price_protection_report_html,
                       reconcile, reconciliation_report_html)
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
    def test_legacy_summary_constructor_does_not_invent_an_exposure_calendar(self):
        r = reconcile(example())
        old = Reconciliation(r.start, r.original, r.reconciled, r.without_futures, r.entries,
                             r.fixed, r.spot, r.adjustments, r.internal, r.removed_sales)
        self.assertEqual(old.reconciled, r.reconciled)
        self.assertEqual(old.adjustments, r.adjustments)
        self.assertEqual((old.events, old.gains, old.losses), ((), (), ()))
        for summary in (old, replace(r, events=()), replace(r, gains=r.gains[:-1]),
                        replace(r, losses=())):
            with self.subTest(months=len(summary.gains), events=len(summary.events)):
                with self.assertRaisesRegex(ValueError, "reconcile"):
                    exposure_csv(summary)
        self.assertEqual(exposure_csv(replace(old, events=r.events, gains=r.gains, losses=r.losses)),
                         exposure_csv(r))

    def test_simultaneous_receipts_and_payments_use_their_own_months(self):
        def activity(code, month):
            rows = [["0.00"]*6 for _ in range(12)]
            rows[month-1][0] = "100000.00"
            return [code, "activity", rows, ""]

        # Two distinct units, one common settlement month. Submit in reverse
        # lot order to verify deterministic calendar ordering, including ties.
        base = ["agrofinbr-project-v2", [["2026-01", "3000.00", "1000.00", "0.00", "0.00",
                                         [activity("crop", 4), activity("cattle", 5)]]], []]
        corn = ["sale", "crop", "2026-04", "lot_a", "milho_sc60", "1000.50", "100.00",
                "65.00", "2026-02", "60.00", "2026-05",
                ["2", "68.00", "70.00", "10.00", "2026-03", [["2026-01", "-5000.00"]]]]
        beef = ["sale", "cattle", "2026-05", "lot_b", "boi_arroba", "500.00", "100.00",
                "250.00", "2026-02", "200.00", "2026-03",
                ["1", "280.00", "265.00", "10.00", "2026-03", [["2026-01", "5000.00"]]]]
        plan = ["agrofinbr-reconciliation-v1", base, "2026-01", [beef, corn]]
        with localcontext() as ctx:
            ctx.prec = 4
            r = reconcile(plan)
            export = exposure_csv(r)
        self.assertEqual(r.gains[:3], (5000, 0, 3180))
        self.assertEqual(r.losses[:3], (5000, 0, 60))
        self.assertEqual(r.adjustments[:3], (0, 0, 3120))
        self.assertEqual([m.closing_cash for m in r.reconciled.rows],
                         [3000, 34500, 117620, 117620] + [171650]*8)
        self.assertEqual(r.without_futures.closing_cash, 168530)
        self.assertEqual(r.reconciled.maximum_reserve_shortfall, 0)
        for i, row in enumerate(r.reconciled.rows):
            self.assertEqual(row.closing_cash - r.without_futures.rows[i].closing_cash,
                             sum(r.adjustments[:i+1]))
        self.assertEqual([e.kind for e in r.events],
                         ["ajuste", "ajuste", "fixado", "fixado", "liquidacao", "liquidacao", "livre", "livre"])
        self.assertEqual([(e.contract, e.amount, e.contracts, e.receipt) for e in r.events[4:6]],
                         [("CCM", 3180, 2, "2026-05"), ("BGI", -60, 1, "2026-03")])
        self.assertEqual(r.events[-1], ExposureEvent("2026-05", "livre", "crop", "lot_a", "milho_sc60",
                                                    D(54030), D("900.50"), D(900), D("0.50"),
                                                    "CCM", settlement="2026-03"))
        self.assertEqual((r.events[6].volume, r.events[6].covered, r.events[6].uncovered), (400, 330, 70))
        with self.assertRaises(FrozenInstanceError):
            r.events[0].amount = D(0)
        plan[3].reverse()
        self.assertEqual(exposure_csv(reconcile(plan)), export)
        # Same terminal result. A later BGI inflow leaves a January shortfall.
        beef[-1][-1][0][0] = "2026-02"
        shifted = reconcile(plan)
        self.assertEqual(shifted.reconciled.rows[0].closing_cash, -2000)
        self.assertEqual(shifted.reconciled.maximum_reserve_shortfall, 3000)
        self.assertEqual(shifted.reconciled.closing_cash, r.reconciled.closing_cash)
        self.assertEqual(exposure_csv(r), export)

    def test_exposure_csv_is_a_dated_audit_trail(self):
        report = reconcile(example())
        content = exposure_csv(report)
        self.assertTrue(content.startswith("\ufeffmes;evento;atividade;lote;unidade;volume_fisico;"
                                          "com_futuro;sem_futuro;contrato;contratos_liquidados;"
                                          "mes_recebimento_livre;mes_liquidacao;valor_brl;"
                                          "saldo_sem_futuros_brl;saldo_com_futuros_brl;falta_reserva_brl\r\n"))
        self.assertEqual(content, "\r\n".join(content.splitlines())+"\r\n")
        rows = content.splitlines()[1:]
        self.assertTrue(all(len(row.split(";")) == 16 for row in rows))
        self.assertEqual(rows[4:9], [
            "2026-11;ajuste;crop;lot;milho_sc60;;;;CCM;;2026-12;;-60000,00;;;",
            "2026-11;fechamento;;;;;;;;;;;;3000,00;-57000,00;58000,00",
            "2026-12;liquidacao;crop;lot;milho_sc60;;;;CCM;20;2026-12;;14600,00;;;",
            "2026-12;livre;crop;lot;milho_sc60;9000,00;9000,00;0,00;CCM;;;2026-12;540000,00;;;",
            "2026-12;fechamento;;;;;;;;;;;;573000,00;527600,00;0,00",
        ])
        self.assertEqual(rows[9], "2027-01;fixado;crop;lot;milho_sc60;6000,00;;;;;;;408000,00;;;")
        self.assertEqual(rows[-1], "2027-06;fechamento;;;;;;;;;;;;769000,00;723600,00;0,00")
        self.assertEqual(len(rows), 16)
        self.assertNotIn("silage", content)

    def test_zero_settlement_and_unprotected_receipts_remain_explicit(self):
        data = example()
        sale = data[3][0]
        sale[-1][-1][0][1] = "-45400.00"
        report = reconcile(data)
        self.assertIn("2026-12;liquidacao;crop;lot;milho_sc60;;;;CCM;20;2026-12;;0,00;;;",
                      exposure_csv(report))
        sale[-1] = []
        report = reconcile(data)
        self.assertIn("2026-12;livre;crop;lot;milho_sc60;9000,00;0,00;9000,00;;;;;540000,00;;;",
                      exposure_csv(report))
        sale[6], sale[9], sale[10] = sale[5], "", ""
        self.assertEqual([e.kind for e in reconcile(data).events], ["fixado"])
        data[3].pop(0)
        report = reconcile(data)
        self.assertEqual(report.events, ())
        self.assertEqual(exposure_csv(report).count(";fechamento;"), 12)

    def test_physical_units_preserved_without_conversion(self):
        self.assertEqual(len(set(UNITS)), 72)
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
            with redirect_stdout(StringIO()) as stream:
                self.assertEqual(main(["reconcile", str(path), "--exposure-csv"]), 0)
            self.assertEqual(stream.getvalue(), exposure_csv(reconcile(example())))
            with redirect_stdout(StringIO()) as stream:
                self.assertEqual(main(["reconcile", str(path)]), 0)
            self.assertEqual(json.loads(stream.getvalue())["events"][0]["amount"], "-60000.00")
            with redirect_stderr(StringIO()), self.assertRaises(SystemExit) as exit_code:
                main(["reconcile", str(path), "--csv", "--exposure-csv"])
            self.assertEqual(exit_code.exception.code, 2)

    def test_reconciliation_html_report_and_cli(self):
        with localcontext() as ctx:
            ctx.prec = 4
            report_low = reconciliation_report_html(reconcile(example()))
        scenario = reconcile(example())
        html = reconciliation_report_html(scenario)
        self.assertEqual(html, report_low)
        self.assertTrue(html.startswith("<!doctype html>"))
        self.assertIn("default-src 'none'", html)
        self.assertNotIn("<script", html)
        self.assertEqual(html.count('id="chart-key"'), 1)
        self.assertEqual(html.count('id="chart-scale"'), 1)
        self.assertIn('id="reconciliation-chart"', html)
        self.assertIn('id="exposure-events"', html)
        self.assertEqual(html.count('tabindex="0" role="region"'), 2)
        self.assertIn("white-space:nowrap", html)
        self.assertIn("@page{size:A4 landscape", html)
        self.assertIn(".warn{", html)
        for token in (
            "R$ 721.000,00", "R$ 769.000,00", "R$ 723.600,00",
            "R$ 58.000,00", "R$ 4.000,00", "-R$ 45.400,00",
            "2026-11 (+R$ 58.000,00)", "Ganhos futuros", "Perdas futuros",
            "ajuste", "liquidacao", "livre", "fixado", "—",
        ):
            self.assertIn(token, html)

        # Legacy 10-arg constructor omits gross futures columns and empty events table.
        legacy = Reconciliation(
            scenario.start, scenario.original, scenario.reconciled,
            scenario.without_futures, scenario.entries, scenario.fixed,
            scenario.spot, scenario.adjustments, scenario.internal,
            scenario.removed_sales,
        )
        legacy_html = reconciliation_report_html(legacy)
        self.assertNotIn("Ganhos futuros", legacy_html)
        self.assertNotIn("Perdas futuros", legacy_html)
        self.assertIn("reconcile()", legacy_html)
        self.assertNotIn("<th>Evento</th>", legacy_html)

        # Internal-only reconciliation: 12 explicit monthly rows, no empty event table.
        internal_data = example()
        internal_data[3].pop(0)
        internal_html = reconciliation_report_html(reconcile(internal_data))
        self.assertIn("Ganhos futuros", internal_html)
        self.assertIn("apenas eliminações de repasses internos", internal_html)
        self.assertNotIn("<th>Evento</th>", internal_html)

        # Validation & XSS guards.
        with self.assertRaises(TypeError):
            reconciliation_report_html({})
        with self.assertRaises(ValueError):
            reconciliation_report_html(replace(scenario, start="2026-13"))
        with self.assertRaises(ValueError):
            reconciliation_report_html(replace(scenario, fixed=scenario.fixed[:-1]))
        escaped = reconciliation_report_html(scenario, title="<script>alert(1)</script>")
        self.assertNotIn("<script>alert(1)</script>", escaped)
        self.assertIn("&lt;script&gt;alert(1)&lt;/script&gt;", escaped)
        with self.assertRaises(ValueError):
            reconciliation_report_html(scenario, title="linha\nquebrada")

        # Price protection report also includes .warn CSS styling when active.
        pp_html = price_protection_report_html(
            price_protection(100, 110, 8000, 150, 115, 112, 115, 3)
        )
        self.assertIn(".warn{", pp_html)
        self.assertIn('class="warn"', pp_html)

        # CLI --html / --title under PYTHONUTF8=0 and mutually exclusive flags.
        with TemporaryDirectory() as folder:
            path = Path(folder) / "test.json"
            path.write_text(json.dumps(example()), encoding="utf8")
            env = os.environ.copy()
            env["PYTHONUTF8"] = "0"
            env["PYTHONPATH"] = str(Path(__file__).resolve().parents[1] / "src")
            proc = subprocess.run(
                [sys.executable, "-m", "agrofinbr", "reconcile", str(path), "--html", "--title", "Teste safra"],
                capture_output=True, text=True, encoding="utf-8", env=env, timeout=30,
            )
            self.assertEqual(proc.returncode, 0, proc.stderr)
            self.assertIn("AgroFinBR | Teste safra", proc.stdout)
            with redirect_stderr(StringIO()) as err:
                rc = main(["reconcile", str(path), "--title", "Sem html"])
            self.assertNotEqual(rc, 0)
            self.assertIn("--title requires --html", err.getvalue())
            for flag in ("--csv", "--exposure-csv"):
                with redirect_stderr(StringIO()), self.assertRaises(SystemExit) as exit_code:
                    main(["reconcile", str(path), flag, "--html"])
                self.assertEqual(exit_code.exception.code, 2)
