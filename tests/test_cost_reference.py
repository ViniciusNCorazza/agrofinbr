"""Synthetic unit, CLI, CSV/HTML reporting, and boundary tests for agrofinbr.cost_reference."""
from contextlib import redirect_stderr, redirect_stdout
import csv
from decimal import Decimal as D
from io import StringIO
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import unittest

from agrofinbr import (
    COST_PRODUCTS,
    CompatiblePriceMatch,
    comparable_cost_cohort,
    compare_cost_to_price,
    compare_costs_to_market,
    cost_comparison_csv,
    cost_comparison_html,
    filter_cost_references,
    match_cost_prices,
    parse_cost_report,
    parse_selected_cost,
    portable_cost_reference,
    portable_cost_reference_json,
    read_cost_report,
    read_selected_cost,
    reference_cost_scenario,
)
from agrofinbr.cli import main

ROOT = Path(__file__).resolve().parents[1]
SHA = "a" * 64
URL = (
    "https://www.gov.br/conab/pt-br/atuacao/informacoes-agropecuarias/"
    "custos-de-producao/arquivos-custo-de-producao/agricolas/example.xls/@@download/file"
)


def _cost_row(
    sheet: str,
    year: str,
    total_ha: D,
    *,
    source: str = "milho1",
    city: str = "Carira",
    uf: str = "SE",
    tech: str = "Plantio direto",
    productivity: str = "6000",
    stage: str | None = None,
    variavel_ha: D | None = None,
):
    op_ha = total_ha - D(1000)
    var_ha = total_ha - D(2000) if variavel_ha is None else variavel_ha
    sacks = D(productivity) / D(60)
    return {
        "sheet": sheet,
        "status": "accepted_local",
        "source_group": source,
        "source_url": URL,
        "source_sha256": SHA,
        "municipality": city,
        "uf": uf,
        "harvest": f"3ª SAFRA - {year}/{year[2:]}",
        "reference_month": f"{year}-03",
        "productivity_kg_ha": productivity,
        "technical_description": [tech],
        "crop_description": ["MILHO"],
        "calculation_basis": ["Ex-Ant"],
        "report_type": ["Estimado"],
        "cultivation_stage": stage,
        "productivity_basis": "explicit_per_hectare",
        "costs": {
            "variavel": {
                "brl_ha": str(var_ha),
                "brl_sc60kg": str(var_ha / sacks),
                "cells": {"brl_ha": "B8", "brl_sc60kg": "C8"},
            },
            "operacional": {
                "brl_ha": str(op_ha),
                "brl_sc60kg": str(op_ha / sacks),
                "cells": {"brl_ha": "B9", "brl_sc60kg": "C9"},
            },
            "total": {
                "brl_ha": str(total_ha),
                "brl_sc60kg": str(total_ha / sacks),
                "cells": {"brl_ha": "B10", "brl_sc60kg": "C10"},
            },
        },
    }


def _cost_fixture():
    return {
        "audit": {
            "source": "milho1",
            "sha256": SHA,
            "url": URL,
            "worksheets": 6,
            "counts": {"accepted_local": 4, "review": 1, "index": 1},
        },
        "sheets": [
            _cost_row("a", "2024", D(5000)),
            _cost_row("b", "2025", D(6000)),
            _cost_row("c", "2025", D(7000), city="Outro município"),
            _cost_row("d", "2025", D(8000), tech="Outro sistema"),
            {"sheet": "e", "status": "review", "reason": "unknown"},
            {"sheet": "Indice", "status": "index"},
        ],
    }


def _market_fixture():
    return [
        "agrofinbr-market-v1",
        [
            ["milho", "Carira - SE", "BRL/sc60kg", "producer", "monthly", "local", [["2024-03-01", "80"], ["2025-03-01", "90"]]],
            ["milho", "Carira/SE", "BRL/sc60kg", "producer", "monthly", "conab_siagro", [["2024-03-15", "79.5"]]],
            ["milho", "SE", "BRL/sc60kg", "producer", "monthly", "local", [["2024-03-01", "100"]]],
            ["milho", "Carira - SE", "BRL/sc60kg", "wholesale", "monthly", "local", [["2024-03-01", "100"]]],
            ["milho", "Carira - SE", "BRL/sc60kg", "producer", "weekly", "local", [["2024-03-01", "100"]]],
            ["milho", "Carira - SE", "BRL/kg", "producer", "monthly", "local", [["2024-03-01", "100"]]],
        ],
    ]


class CostReferenceTests(unittest.TestCase):
    def test_mamona_local_portable_reference_without_inferred_market(self):
        from agrofinbr.cost_reference import COST_MARKET_MAP
        data=_cost_fixture()
        data["audit"]["source"]="mamona"
        for row in data["sheets"]:
            if row["status"]=="accepted_local":
                row["source_group"]="mamona"
                row["crop_description"]=["MAMONA"]
        parsed=parse_cost_report(json.dumps(data),as_of="2026-12-09")
        self.assertIn("mamona",COST_PRODUCTS)
        self.assertEqual(len(parsed.accepted),4)
        ref=parsed.accepted[0]
        self.assertEqual(ref.source_group,"mamona")
        self.assertEqual(parse_selected_cost(portable_cost_reference_json(ref),
                                            as_of="2026-12-09"),ref)
        self.assertNotIn("mamona",COST_MARKET_MAP)

    def test_parse_filter_cohort_and_portable_roundtrip(self):
        payload = _cost_fixture()
        payload["sheets"][0]["costs"]["total"]["brl_ha"] = "5000.000"
        payload["sheets"][0]["costs"]["total"]["brl_sc60kg"] = "50.000"
        payload["sheets"][0]["productivity_kg_ha"] = "6000.000"
        payload["sheets"][0]["unknown_private_field"] = "strip me"

        summary = parse_cost_report(json.dumps(payload), as_of="2026-12-09")
        self.assertEqual(summary.source, "milho1")
        self.assertEqual(summary.worksheets, 6)
        self.assertEqual(len(summary.accepted), 4)
        self.assertEqual(summary.review_count, 1)
        self.assertEqual(summary.index_count, 1)
        self.assertIn("milho1", COST_PRODUCTS)

        filtered = filter_cost_references(
            summary.accepted, municipality="Carira", technical="plantio"
        )
        self.assertEqual([r.sheet for r in filtered], ["b", "a"])

        cohort = comparable_cost_cohort(summary.accepted, summary.accepted[0])
        self.assertEqual([r.sheet for r in cohort], ["a", "b"])

        portable = portable_cost_reference(summary.accepted[0])
        self.assertEqual(portable["sheets"][0]["costs"]["total"]["brl_ha"], "5000.000")
        self.assertEqual(portable["sheets"][0]["productivity_kg_ha"], "6000.000")
        self.assertNotIn("unknown_private_field", json.dumps(portable))

        selected = parse_selected_cost(portable_cost_reference_json(summary.accepted[0]), as_of="2026-12-09")
        self.assertEqual(selected, summary.accepted[0])

    def test_parse_rejects_corruptions_and_coffee_missing_stage(self):
        mutators = [
            lambda d: d["sheets"][0]["costs"]["total"].__setitem__("brl_ha", "5001x"),
            lambda d: d["sheets"][0]["costs"]["total"].__setitem__("brl_sc60kg", "80"),
            lambda d: d["sheets"][0]["costs"]["operacional"].__setitem__("brl_ha", "2500"),
            lambda d: d["sheets"][0]["costs"]["operacional"].__setitem__("brl_sc60kg", "25"),
            lambda d: d["sheets"][0].__setitem__("source_sha256", "b" * 64),
            lambda d: d["sheets"][0].__setitem__("reference_month", "2027-01"),
            lambda d: d["sheets"][0].__setitem__("uf", "XX"),
            lambda d: d["sheets"][1].__setitem__("sheet", d["sheets"][0]["sheet"]),
            lambda d: d["audit"]["counts"].__setitem__("accepted_local", 5),
            lambda d: d["audit"].__setitem__("url", "https://example.com/conab.xls"),
            lambda d: d["audit"].__setitem__("url", URL.replace("agricolas/", "agricolas/../")),
        ]
        for mutate in mutators:
            broken = _cost_fixture()
            mutate(broken)
            with self.assertRaises(ValueError):
                parse_cost_report(json.dumps(broken), as_of="2026-12-09")

        with self.assertRaises(ValueError):
            parse_cost_report('{"audit": NaN, "sheets": []}', as_of="2026-12-09")

        coffee = {
            "audit": {
                "source": "arabica",
                "sha256": SHA,
                "url": URL,
                "worksheets": 1,
                "counts": {"accepted_local": 1, "review": 0, "index": 0},
            },
            "sheets": [_cost_row("caf", "2025", D(5000), source="arabica", stage=None)],
        }
        with self.assertRaises(ValueError):
            parse_cost_report(json.dumps(coffee), as_of="2026-12-09")
        coffee["sheets"][0]["cultivation_stage"] = "Produção"
        parsed_coffee = parse_cost_report(json.dumps(coffee), as_of="2026-12-09")
        self.assertEqual(parsed_coffee.accepted[0].cultivation_stage, "Produção")

        # Multi-row report rejected by parse_selected_cost
        with self.assertRaises(ValueError):
            parse_selected_cost(json.dumps(_cost_fixture()), as_of="2026-12-09")
        # >32 KiB rejected by parse_selected_cost
        with self.assertRaises(ValueError):
            parse_selected_cost(" " * 32769)

    def test_price_matching_confirmation_spreads_bands_zero_guard_and_scenario(self):
        summary = parse_cost_report(json.dumps(_cost_fixture()), as_of="2026-12-09")
        ref = summary.accepted[0]  # 2024-03: var=30, op=40, tot=50 BRL/sc60kg
        market = _market_fixture()

        matches = match_cost_prices(ref, market, as_of="2026-12-09")
        self.assertEqual(len(matches), 2)
        self.assertEqual([m.source for m in matches], ["local", "conab_siagro"])

        batch = compare_costs_to_market(summary.accepted, market, commercial_compatibility_confirmed=True, as_of="2026-12-09")
        self.assertEqual(len(batch), 4)
        self.assertEqual([c.reference.sheet for c in batch], ["a", "a", "b", "d"])
        with self.assertRaises(ValueError):
            compare_costs_to_market(summary.accepted, market, commercial_compatibility_confirmed=False, as_of="2026-12-09")

        # Confirmation must be exact bool True
        for bad_flag in (False, 1, "true", None):
            with self.assertRaises(ValueError):
                compare_cost_to_price(ref, matches[0], commercial_compatibility_confirmed=bad_flag)  # type: ignore[arg-type]

        # Duplicate monthly point rejected
        dup_market = _market_fixture()
        dup_market[1][0][6].append(["2024-03-02", "81"])
        with self.assertRaises(ValueError):
            match_cost_prices(ref, dup_market, as_of="2026-12-09")

        # Coverage bands and zero variable cost guard
        for price_val, expected_band in (
            ("25", "below_variavel"),
            ("35", "covers_variavel_only"),
            ("45", "covers_operacional_only"),
            ("80", "covers_total"),
        ):
            m = CompatiblePriceMatch("milho", "Carira (SE)", "BRL/sc60kg", "producer", "monthly", "deral", "2024-03-20", "2024-03", D(price_val))
            cmp = compare_cost_to_price(ref, m, commercial_compatibility_confirmed=True)
            self.assertEqual(cmp.coverage_band, expected_band)

        zero_var_report = {
            "audit": {"source": "milho1", "sha256": SHA, "url": URL, "worksheets": 1, "counts": {"accepted_local": 1, "review": 0, "index": 0}},
            "sheets": [_cost_row("z", "2024", D(5000), variavel_ha=D(0))],
        }
        zero_ref = parse_cost_report(json.dumps(zero_var_report), as_of="2026-12-09").accepted[0]
        cmp_zero = compare_cost_to_price(zero_ref, matches[0], commercial_compatibility_confirmed=True)
        self.assertIsNone(cmp_zero.price_to_variavel_pct)

        # Incompatible market label / month rejected
        wrong_city = CompatiblePriceMatch("milho", "Sorriso - MT", "BRL/sc60kg", "producer", "monthly", "local", "2024-03-01", "2024-03", D("80"))
        with self.assertRaises(ValueError):
            compare_cost_to_price(ref, wrong_city, commercial_compatibility_confirmed=True)

        # Scenario calculations
        scen = reference_cost_scenario(ref, 10, 80)
        self.assertEqual(scen.quantity_sc60kg, D(1000))
        self.assertEqual(scen.revenue, D(80000))
        self.assertEqual(scen.total_cost, D(50000))
        self.assertEqual(scen.result_over_total, D(30000))
        self.assertEqual(scen.break_even_price_brl_sc60kg, D(50))
        self.assertEqual(scen.break_even_yield_sc60kg_ha, D("62.5"))

        zero_price_scen = reference_cost_scenario(ref, 10, 0)
        self.assertEqual(zero_price_scen.result_over_total, D(-50000))
        self.assertIsNone(zero_price_scen.break_even_yield_sc60kg_ha)

    def test_csv_injection_and_html_reporting(self):
        payload = _cost_fixture()
        payload["sheets"][0]["municipality"] = "=Carira<script>alert(1)</script>"
        summary = parse_cost_report(json.dumps(payload), as_of="2026-12-09")
        ref = summary.accepted[0]
        match = CompatiblePriceMatch(
            "milho",
            "=Carira<script>alert(1)</script> - SE",
            "BRL/sc60kg",
            "producer",
            "monthly",
            "local",
            "2024-03-01",
            "2024-03",
            D("25"),
        )
        cmp = compare_cost_to_price(ref, match, commercial_compatibility_confirmed=True)
        scen = reference_cost_scenario(ref, 10, "25")

        raw_csv = cost_comparison_csv((cmp,))
        rows = list(csv.reader(StringIO(raw_csv)))
        self.assertEqual(len(rows), 2)
        self.assertEqual(rows[1][1], "'=Carira<script>alert(1)</script>")
        self.assertEqual(rows[1][21], "-25")
        self.assertEqual(rows[1][25], "below_variavel")

        html = cost_comparison_html((cmp,), scenario=scen)
        self.assertIn("default-src 'none'; style-src 'unsafe-inline'", html)
        self.assertNotIn("<script>alert(1)</script>", html)
        self.assertIn("&lt;script&gt;alert(1)&lt;/script&gt;", html)
        self.assertIn('id="chart-key"', html)
        self.assertIn('id="chart-scale"', html)
        self.assertIn("-R$ 25,00", html)
        self.assertIn("Produtividade de equilíbrio sobre CT", html)

        empty_html = cost_comparison_html(())
        self.assertNotIn('id="chart-key"', empty_html)
        self.assertIn("Nenhum gráfico ou tabela vazia foi gerado", empty_html)

    def test_cli_cost_references_and_compare_including_cp1252_subprocess(self):
        with tempfile.TemporaryDirectory() as tmp:
            cost_path = Path(tmp) / "cost.json"
            market_path = Path(tmp) / "market.json"
            cost_path.write_text(json.dumps(_cost_fixture()), encoding="utf-8")
            market_path.write_text(json.dumps(_market_fixture()), encoding="utf-8")

            # Read/selected file helpers
            loaded = read_cost_report(cost_path, as_of="2026-12-09")
            self.assertEqual(len(loaded.accepted), 4)
            sel_path = Path(tmp) / "selected.json"
            sel_path.write_text(portable_cost_reference_json(loaded.accepted[0]), encoding="utf-8")
            self.assertEqual(read_selected_cost(sel_path, as_of="2026-12-09"), loaded.accepted[0])

            # 1) cost-references JSON & --export-sheet
            out = StringIO()
            with redirect_stdout(out):
                rc = main(["cost-references", str(cost_path), "--municipality", "Carira", "--as-of", "2026-12-09"])
            self.assertEqual(rc, 0)
            self.assertEqual(json.loads(out.getvalue())["matched_count"], 3)

            exp_out = StringIO()
            with redirect_stdout(exp_out):
                rc = main(["cost-references", str(cost_path), "--export-sheet", "a", "--as-of", "2026-12-09"])
            self.assertEqual(rc, 0)
            self.assertEqual(parse_selected_cost(exp_out.getvalue(), as_of="2026-12-09").sheet, "a")

            # 2) cost-compare without confirmation lists candidates only & refuses --csv/--html
            cand_out = StringIO()
            with redirect_stdout(cand_out):
                rc = main(["cost-compare", str(cost_path), str(market_path), "--as-of", "2026-12-09"])
            self.assertEqual(rc, 0)
            cand_data = json.loads(cand_out.getvalue())
            self.assertFalse(cand_data["commercial_compatibility_confirmed"])
            self.assertEqual(cand_data["matched_references"], 3)

            err = StringIO()
            with redirect_stderr(err):
                rc = main(["cost-compare", str(cost_path), str(market_path), "--csv", "--as-of", "2026-12-09"])
            self.assertEqual(rc, 1)
            self.assertIn("Confirm commercial compatibility", err.getvalue())

            # 3) Subprocess under PYTHONUTF8=0 verifying exact UTF-8 CSV/HTML bytes on Windows
            env = {**os.environ, "PYTHONPATH": str(ROOT / "src"), "PYTHONUTF8": "0"}
            env.pop("PYTHONIOENCODING", None)

            html_proc = subprocess.run(
                [
                    sys.executable,
                    "-m",
                    "agrofinbr",
                    "cost-compare",
                    str(cost_path),
                    str(market_path),
                    "--sheet",
                    "b",
                    "--area-ha",
                    "10",
                    "--confirm-commercial-compatibility",
                    "--as-of",
                    "2026-12-09",
                    "--html",
                ],
                cwd=ROOT,
                env=env,
                capture_output=True,
                timeout=15,
            )
            self.assertEqual(html_proc.returncode, 0, html_proc.stderr.decode("utf-8", "replace"))
            html_out = html_proc.stdout.decode("utf-8")
            self.assertIn("Preço ao produtor", html_out)
            self.assertIn("Cenário econômico condicional", html_out)

            csv_proc = subprocess.run(
                [
                    sys.executable,
                    "-m",
                    "agrofinbr",
                    "cost-compare",
                    str(cost_path),
                    str(market_path),
                    "--confirm-commercial-compatibility",
                    "--as-of",
                    "2026-12-09",
                    "--csv",
                ],
                cwd=ROOT,
                env=env,
                capture_output=True,
                timeout=15,
            )
            self.assertEqual(csv_proc.returncode, 0, csv_proc.stderr.decode("utf-8", "replace"))
            self.assertNotIn(b"\r\r\n", csv_proc.stdout)
            decoded_csv = csv_proc.stdout.decode("utf-8")
            self.assertIn("covers_total", decoded_csv)
            self.assertTrue(re.search(r",a," + SHA, decoded_csv))
