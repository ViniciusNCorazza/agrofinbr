"""Synthetic dairy workbooks only."""
import sys
import unittest
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from inspect_conab_dairy import inspect_sheet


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
