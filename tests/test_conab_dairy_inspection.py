"""Synthetic dairy workbooks only."""
import sys
import unittest
from unittest.mock import patch
from datetime import date
from decimal import Decimal
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from inspect_conab_dairy import ITEMS, SUMS, TOTAL_LABELS, index_profiles, inspect_sheet, inspect_workbook, reconcile


def fixture():
    return [["Custo de produção estimado"], ["Leite"], [2024], ["Município: Exemplo"], ["UF: GO"],
            ["A preços de:", "MAR/2024"], ["Produção de leite", 10, "l/dia"],
            ["", "Atividade", "Leite"], ["Discriminação", "Leiteira", ""], ["", "R$/ano", "R$/l"],
            ["Custo variável", 100, 0.01], ["Custo operacional", 200, 0.02], ["Custo total", 400, 0.03]]


class DairyInspectionTests(unittest.TestCase):
    def inspect(self, rows):
        return inspect_sheet("Exemplo", rows, date(2025, 1, 1))

    def test_keeps_both_reported_amounts_in_review(self):
        result = self.inspect(fixture())
        self.assertEqual(result["status"], "review")
        self.assertEqual(result["reference_month"], "2024-03")
        self.assertEqual(result["litres_day"], "10")
        self.assertEqual(result["reported_costs"]["CUSTO TOTAL"],
                         {"activity_brl_year": "400", "milk_brl_l": "0.03",
                          "annual_cell": "B13", "per_litre_cell": "C13"})

    def test_partial_ambiguous_and_invalid_rows_stay_in_review(self):
        for row, value in [(1, ["Soja"]), (5, ["A preços de:", "MAR/2026"]),
                           (6, ["Produção de leite", 10, "l/mês"]), (9, ["", "R$/l", "R$/ano"]),
                           (12, ["Custo total", "400", 0.03]), (12, ["Custo variável", 0, 0])]:
            with self.subTest(row=row, value=value):
                rows = fixture()
                rows[row] = value
                self.assertNotIn("reported_costs", self.inspect(rows))
        self.assertEqual(inspect_sheet("Índice", [], date.today())["status"], "index")


    def test_header_conflicts_survive_missing_month(self):
        rows = fixture()
        rows[5] = ["", ""]
        report = inspect_sheet("Outro-GO-2023", rows, date(2025, 1, 1))
        self.assertEqual(report["reason"], "unknown_reference_month")
        self.assertEqual(report["identity_flags"], ["municipality_conflict", "year_conflict"])
        self.assertEqual(report["municipality_cell"], "A4")

    def test_only_matching_state_suffix_can_unlock_index_profile(self):
        rows = fixture()
        profiles = [("EXEMPLO", "GO", 2024, 2024, "Agricultura Familiar", "A2")]
        rows[3] = ["Município: Exemplo (GO)"]
        report = inspect_sheet("Exemplo-GO-2024", rows, date(2025, 1, 1), profiles)
        self.assertEqual(report["enterprise_evidence"], ["Índice!A2"])
        for city in ("Exemplo (SC)", "Exemplo Familiar", "Outro"):
            rows[3] = ["Município: " + city]
            report = inspect_sheet("Exemplo-GO-2024", rows, date(2025, 1, 1), profiles)
            self.assertIn("identity_flags", report)
            self.assertNotIn("enterprise_type", report)

    @patch("inspect_conab_dairy.workbook_rows")
    def test_duplicate_data_and_same_month_distinct_profiles(self, read):
        a, b, c = fixture(), fixture(), fixture()
        for rows in (a, b, c):
            rows[0] = ["Custo de produção estimado - Agricultura familiar"]
        b[-1].append("extra formatting")
        c[-1][1] += 1
        read.return_value = [("Exemplo-GO-2024", a), ("Outro-GO-2024", b), ("Terceiro", c)]
        reports = inspect_workbook(b"", date(2025, 1, 1))
        for i, report in enumerate(reports):
            self.assertIn("same_location_month", report["identity_flags"])
            self.assertEqual("duplicate_columns_abc" in report["identity_flags"], i < 2)
            self.assertNotIn("enterprise_type", report)
            self.assertEqual(report["status"], "review")


class ReconciliationTests(unittest.TestCase):
    @staticmethod
    def schedule():
        rows = [["", "", ""] for _ in range(54)]
        for i in ITEMS:
            rows[i-1] = ["Item sintético", 7300, 2 if i in (23, 24) else 1.5]
        for i, label in [(23, "Material de ordenha"), (24, "Transporte do leite"),
                         (25, "Energia e combustível"), (13, "Serviços especializados")]:
            rows[i-1][0] = label
        for i, parts in SUMS.items():
            rows[i-1] = [TOTAL_LABELS[i], *(sum(rows[j-1][c] for j in parts) for c in (1, 2))]
        return rows

    def test_reconciles_each_column_and_allocation(self):
        result = reconcile(self.schedule(), Decimal("10"))
        self.assertEqual(Decimal(result["days_equivalent"]), 365)
        self.assertEqual(Decimal(result["shared_cost_fraction"]), Decimal("0.75"))
        self.assertEqual(result["energy_treatment"], "allocated")

    def test_refuses_divergent_total_and_impossible_duration(self):
        rows = self.schedule()
        self.assertEqual(reconcile(rows, Decimal("9"))["reason"], "implied_days_exceed_year")
        rows[53][2] += 0.01
        self.assertEqual(reconcile(rows, Decimal("10"))["reason"], "subtotal_mismatch_C54")

    def test_shorter_header_preserves_source_coordinates(self):
        rows = self.schedule()
        rows[:10] = fixture()[:10]
        del rows[2]
        result = inspect_sheet("Exemplo", rows, date(2025, 1, 1))
        self.assertEqual(result["volume_cell"], "B6")
        self.assertEqual(result["reported_costs"]["CUSTO TOTAL"]["annual_cell"], "B53")
        self.assertEqual(result["reconciliation"]["volume_anchor"], "B23/C23")
        rows[52][2] += 0.01
        result = inspect_sheet("Exemplo", rows, date(2025, 1, 1))
        self.assertEqual(result["reconciliation"]["reason"], "subtotal_mismatch_C53")

    def test_transport_anchors_allocated_milking_material(self):
        rows = self.schedule()
        rows[22][2] = 1.5
        for i, parts in SUMS.items():
            rows[i-1][2] = sum(rows[j-1][2] for j in parts)
        result = reconcile(rows, Decimal("10"))
        self.assertEqual(result["volume_anchor"], "B24/C24")
        self.assertEqual(result["milking_material_treatment"], "allocated")
        self.assertEqual(Decimal(result["shared_cost_fraction"]), Decimal("0.75"))

    def test_common_ratio_does_not_identify_the_volume_or_fraction(self):
        rows = self.schedule()
        for i in ITEMS:
            rows[i-1][2] = 2
        for i, parts in SUMS.items():
            rows[i-1][2] = sum(rows[j-1][2] for j in parts)
        for daily, reason in [(9, "implied_days_exceed_year"), (10, "uniform_ratio_only")]:
            with self.subTest(daily=daily):
                result = reconcile(rows, Decimal(daily))
                self.assertEqual(result["reason"], reason)
                self.assertEqual(result["status"], "review")
                self.assertNotIn("annual_litres_implied", result)
                scenario = result["uniform_ratio_scenario"]
                self.assertEqual(Decimal(scenario["annual_litres"]), daily * 365)
                self.assertEqual(Decimal(scenario["common_fraction"]), Decimal(daily) / 10)

    def test_energy_direct_and_milking_material_allocated(self):
        rows = self.schedule()
        rows[23][1:] = [0, 0]
        rows[22][2], rows[24][2] = 1.5, 2
        for i, parts in SUMS.items():
            rows[i-1][1:] = [sum(rows[j-1][c] for j in parts) for c in (1, 2)]
        result = reconcile(rows, Decimal("10"))
        self.assertEqual(result["volume_anchor"], "B25/C25")
        self.assertEqual(result["energy_treatment"], "direct")
        self.assertEqual(result["milking_material_treatment"], "allocated")
        self.assertEqual(Decimal(result["shared_cost_fraction"]), Decimal("0.75"))
        self.assertEqual(reconcile(rows, Decimal("9"))["status"], "review")

    def test_unit_hypothesis_cannot_promote_an_ambiguous_header(self):
        for label in ["R$", "R$/l"]:
            rows = self.schedule()
            rows[:10] = fixture()[:10]
            rows[9][1] = label
            report = inspect_sheet("Exemplo", rows, date(2025, 1, 1))
            self.assertEqual(report["reason"], "unknown_cost_columns")
            self.assertEqual(report["activity_unit_label"], label)
            self.assertNotIn("reported_costs", report)
            self.assertEqual(report["if_activity_column_is_annual"]["status"], "numerically_reconciled")

    def test_zero_specific_costs_keep_calendar_scenario_conditional(self):
        rows = self.schedule()
        for i in (23, 24, 25):
            rows[i-1][1:] = [0, 0]
        for i, parts in SUMS.items():
            rows[i-1][1:] = [sum(rows[j-1][c] for j in parts) for c in (1, 2)]
        result = reconcile(rows, Decimal("10"))
        self.assertEqual(result["reason"], "missing_positive_allocation_anchor")
        self.assertEqual(Decimal(result["uniform_ratio_scenario"]["common_fraction"]), Decimal("0.75"))
        self.assertNotIn("annual_litres_implied", result)

    def test_profile_dates_and_change_note(self):
        rows = [["Tipo de Empreendimento", "Município", "UF", "Período"],
                ["Agricultura Familiar", "Exemplo", "GO", "2014 a 2025"],
                ["Agricultura Familiar*", "Outro", "GO", "2014 a 2025"]]
        self.assertEqual(index_profiles(rows), [("EXEMPLO", "GO", 2014, 2025, "Agricultura Familiar", "A2")])
