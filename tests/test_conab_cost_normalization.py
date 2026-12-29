"""Synthetic fixtures only: exercise the source layout contract."""
import sys
import unittest
from datetime import date, datetime
from decimal import Decimal
from pathlib import Path

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
from normalize_conab_costs import (normalize_sheet, summarize_review_diagnostics,
                                  normalize_tonne_sheet, native_tonne_report,
                                  classify_reconciliation_mismatch,
                                  classify_productivity_pattern,
                                  classify_header_rejection)
from check_conab_tonne_report import validate as validate_native

CUT=date(2026,12,9)
URL="https://www.gov.br/conab/example"
SHA="a"*64


def modern():
    return [
        ["Custo de Produção - Resumo","","","",""],
        ["AGRICULTURA EMPRESARIAL - MILHO - PLANTIO DIRETO","","","",""],
        ["3ª SAFRA - 2024/24 - Carira - SE","","","",""],
        ["Ciclo de Cultura: ANUAL","Tipo do Relatório: Estimado","","",""],
        ["Mês/Ano: Março/2024","","","",""],
        ["Produtividade Média: 6000,00 kg/ha","Ex-Ant","","",""],
        ["DISCRIMINAÇÃO","CUSTO POR HA","CUSTO / 60 kg","PARTICIPAÇÃO CV(%)","PARTICIPAÇÃO CT(%)"],
        ["CUSTO VARIÁVEL (A+B+C=D)",3000,30,100,60],
        ["CUSTO OPERACIONAL (D+G=H)",4000,40,100,80],
        ["CUSTO TOTAL (H+I=J)",5000,50,100,100],
    ]


def legacy():
    return [
        ["","Unidade de Produto:",60,"kg"],
        ["CUSTO DE PRODUÇÃO ESTIMADO","","",""],
        ["SOJA - PLANTIO CONVENCIONAL","","",""],
        ["SAFRA DE VERÃO - 2006/2007","","",""],
        ["LOCAL: BARREIRAS-BA","","",""],
        ["Produtividade média:",3000,"kg/ha",""],
        ["","A PREÇOS DE:",datetime(2006,8,1),"PARTICI-"],
        ["DISCRIMINAÇÃO","","","PAÇÃO"],
        ["","(R$/ha)","(R$/60 kg)","(%)"],
        ["CUSTO VARIÁVEL (A+B+C=D)",1000,20,100],
        ["CUSTO OPERACIONAL (D+G=H)",1500,30,100],
        ["CUSTO TOTAL (H+I=J)",2000,40,100],
    ]


def run(rows,source="milho1",name="test"):
    return normalize_sheet(rows,name,source,URL,SHA,CUT)


class CostNormalizationTests(unittest.TestCase):
    def test_modern_preserves_third_crop_and_cell_provenance(self):
        r=run(modern())
        self.assertEqual(r["status"],"accepted_local")
        self.assertEqual(r["harvest"],"3ª SAFRA - 2024/24")
        self.assertEqual(r["reference_month"],"2024-03")
        self.assertEqual(r["municipality"],"Carira")
        self.assertEqual(r["uf"],"SE")
        self.assertEqual(r["productivity_kg_ha"],"6000.00")
        self.assertEqual(r["source_sha256"],SHA)
        self.assertEqual(r["costs"]["total"]["brl_ha"],"5000")
        self.assertEqual(r["costs"]["total"]["cells"],{"brl_ha":"B10","brl_sc60kg":"C10"})

    def test_mamona_explicit_60kg_only(self):
        rows=modern()
        rows[1][0]="AGRICULTURA EMPRESARIAL - MAMONA - PLANTIO DIRETO"
        accepted=run(rows,"mamona")
        self.assertEqual(accepted["status"],"accepted_local")
        self.assertEqual(accepted["source_group"],"mamona")
        self.assertEqual(accepted["costs"]["total"]["brl_sc60kg"],"50")
        self.assertEqual(accepted["costs"]["total"]["cells"]["brl_sc60kg"],"C10")
        rows[6][2]="R$/50 KG"
        rejected=run(rows,"mamona")
        self.assertEqual(rejected["status"],"review")
        self.assertEqual(rejected["reason"],"unverified_cost_columns")
        self.assertIn({"cell":"C7","unit":"sc50kg"},rejected["review_details"]["unit_headers"])
        self.assertNotIn("costs",rejected)

    def test_mamona_rejects_conflicting_and_unspecified_units(self):
        for label in ("R$/SC","R$/50 KG","R$/160 KG"):
            rows=modern()
            rows[1][0]="MAMONA - PLANTIO DIRETO"
            rows[6][2]=label
            self.assertEqual(run(rows,"mamona")["status"],"review")
        rows=modern()
        rows[1][0]="MAMONA - PLANTIO DIRETO"
        rows[6].insert(3,"R$/50 KG")
        self.assertEqual(run(rows,"mamona")["status"],"review")
        rows=modern()
        self.assertEqual(run(rows,"mamona")["reason"],"crop_mismatch")
        rows[1][0]="MAMONA - PLANTIO DIRETO"
        rows[9][2]=51
        self.assertEqual(run(rows,"mamona")["reason"],"inconsistent_unit_total")

    def test_legacy_typed_date_and_explicit_units(self):
        r=run(legacy(),"soja")
        self.assertEqual(r["status"],"accepted_local")
        self.assertEqual(r["reference_month"],"2006-08")
        self.assertEqual(r["municipality"],"BARREIRAS")
        self.assertEqual(r["metadata_cells"]["reference"],"C7")

    def test_column_bands_require_one_numeric_cell(self):
        rows=modern()
        # Explicit column headers delimit bands; source value may be in a
        # later cell in the band. Do not read percentage columns as money.
        rows[6]=["","DISCRIMINAÇÃO","","CUSTO POR HA","","CUSTO / 60 kg","","PARTICIPAÇÃO CV(%)"]
        for i,ha,sc in [(7,3000,30),(8,4000,40),(9,5000,50)]:
            rows[i]=["",rows[i][0],"","",ha,"",sc,100]
        r=run(rows)
        self.assertEqual(r["status"],"accepted_local")
        self.assertEqual(r["costs"]["total"]["cells"],{"brl_ha":"E10","brl_sc60kg":"G10"})
        rows[9][3]=100
        self.assertEqual(run(rows)["reason"],"ambiguous_cost_value")

    def test_intermediate_productivity_basis_and_exact_reconciliation(self):
        rows=[
            ["","","","Custo de Produção - Resumo"],
            ["","","","AGRICULTURA EMPRESARIAL - SOJA - PLANTIO DIRETO"],
            ["","","","SAFRA DE VERÃO - 2011/12 - Barreiras - BA"],
            ["","Ciclo de Cultura: ANUAL","","","","","Tipo do Relatório: Estimado"],
            ["","Mês/Ano: 5/2011"],
            ["","Produtividade","","3000,00 KG","","","","","","","Ex-Ant"],
            ["","DISCRIMINAÇÃO","","","CUSTO POR HA","","","CUSTO / 60KG","PARTICIPAÇÃO CV (%)","","","PARTICIPAÇÃO CT (%)"],
            ["","CUSTO VARIÁVEL (A+B+C=D)","","","","",1000,20,100],
            ["","CUSTO OPERACIONAL (D+G=H)","","","","",1500,30,100],
            ["","CUSTO TOTAL (H+I=J)","","","","",2000,40,100],
        ]
        rows=[r+[""]*(13-len(r)) for r in rows]
        result=run(rows,"soja")
        self.assertEqual(result["status"],"accepted_local")
        self.assertEqual(result["productivity_unit_as_written"],"kg")
        self.assertEqual(result["productivity_basis"],"per_hectare_verified_by_cost_reconciliation")
        self.assertEqual(result["calculation_basis"],["Ex-Ant"])
        self.assertEqual(result["costs"]["total"]["cells"],{"brl_ha":"G10","brl_sc60kg":"H10"})
        rows[9][7]=41
        self.assertEqual(run(rows,"soja")["reason"],"inconsistent_unit_total")
        rows[5][10]=""
        self.assertEqual(run(rows,"soja")["reason"],"ambiguous_productivity")

    def test_legacy_explicit_range_mean_and_location_formats(self):
        for loc in ("BARREIRAS (BA)","BARREIRAS/BA","BARREIRAS BA","BARREIRAS – BA"):
            rows=legacy()
            rows[4][0]="LOCAL: "+loc
            rows[5]=["FAIXA DE PRODUTIVIDADE: 2.700 a 3.300kg/ha","Média:",3000,"kg/ha"]
            with self.subTest(location=loc):
                result=run(rows,"soja")
                self.assertEqual(result["status"],"accepted_local")
                self.assertEqual(result["municipality"],"BARREIRAS")
                self.assertEqual(result["uf"],"BA")
                self.assertEqual(result["productivity_kg_ha"],"3000")

    def test_legacy_embedded_stage_is_preserved(self):
        rows=legacy()
        rows[2][0]="CAFÉ ARÁBICA - CULTIVO SEMI ADENSADO - ETAPA: PRODUÇÃO"
        result=run(rows,"arabica")
        self.assertEqual(result["status"],"accepted_local")
        self.assertEqual(result["cultivation_stage"],"PRODUÇÃO")
        self.assertEqual(result["metadata_cells"]["cultivation_stage"],["A3"])

    def test_legacy_year_resolves_only_against_declared_harvest(self):
        for value,month in [("NOV/06","2006-11"),("23.02.06","2006-02"),("Nov-07","2007-11")]:
            rows=legacy()
            rows[6][2]=value
            with self.subTest(value=value):
                result=run(rows,"soja")
                self.assertEqual(result["status"],"accepted_local")
                self.assertEqual(result["reference_month"],month)
                self.assertEqual(result["reference_year_context"],2006)
        rows=legacy()
        rows[6][2]="NOV/99"
        self.assertEqual(run(rows,"soja")["reason"],"ambiguous_reference_year")
        rows[6][2]="31.02.06"
        self.assertEqual(run(rows,"soja")["reason"],"invalid_reference_date")

    def test_identical_repeated_metadata_preserves_both_cells(self):
        rows=legacy()
        rows[3][1]=rows[3][0]
        rows[4][1]=rows[4][0]
        result=run(rows,"soja")
        self.assertEqual(result["status"],"accepted_local")
        self.assertEqual(result["metadata_cells"]["harvest_repeated"],["A4","B4"])
        self.assertEqual(result["metadata_cells"]["location_repeated"],["A5","B5"])
        rows[3][1]="SAFRA 2009/2010"
        self.assertEqual(run(rows,"soja")["reason"],"ambiguous_harvest")
        rows[3][1]=rows[3][0]
        rows[4][1]="LOCAL: LONDRINA-PR"
        self.assertEqual(run(rows,"soja")["reason"],"missing_location")

    def test_numeric_cost_and_consistency_rules(self):
        for value,reason in [("2023 a 2026","non_numeric_cost"),("5000","non_numeric_cost"),
                             (None,"ambiguous_cost_value"),(-1,"invalid_cost"),(4990,"inconsistent_unit_total")]:
            rows=modern()
            rows[9][1]=value
            with self.subTest(value=value):
                self.assertEqual(run(rows)["reason"],reason)
        rows=modern()
        rows[7][1:3]=[0,0]
        self.assertEqual(run(rows)["costs"]["variavel"]["brl_ha"],"0")
        rows[9][1:3]=[1000,10]
        self.assertEqual(run(rows)["reason"],"invalid_cost_layer_order")

    def test_unknown_metadata_and_units_never_guessed(self):
        for i,j,v,reason in [
            (4,0,"Mês/Ano: Dezembro/2027","invalid_reference_date"),
            (5,0,"Produtividade Média: 6000,00 kg","ambiguous_productivity"),
            (6,2,"CUSTO / 50 kg","unverified_cost_columns"),
            (2,0,"3ª SAFRA - 2024/24","missing_location")]:
            rows=modern()
            rows[i][j]=v
            with self.subTest(reason=reason):
                self.assertEqual(run(rows)["reason"],reason)
        rows=legacy()
        rows[6][2]=38868 # untyped number is not automatically an Excel date
        self.assertEqual(run(rows,"soja")["reason"],"unknown_reference_date")

    def test_written_harvest_and_explicit_effective_report(self):
        rows=legacy()
        rows[1][0]="CUSTO DE PRODUÇÃO EFETIVO"
        rows[2][0]="MILHO 2ª SAFRA - PLANTIO DIRETO"
        rows[3][0]="SEGUNDA SAFRA - 2006/2007"
        result=run(rows,"milho2")
        self.assertEqual(result["status"],"accepted_local")
        self.assertEqual(result["harvest"],"SEGUNDA SAFRA - 2006/2007")
        self.assertEqual(result["report_type"],["CUSTO DE PRODUÇÃO EFETIVO"])
        self.assertEqual(result["metadata_cells"]["harvest"],"A4")
        self.assertEqual(result["metadata_cells"]["report"],["A2"])
        for label in ("PRIMEIRA SAFRA","TERCEIRA SAFRA"):
            rows[3][0]=label+" - 2006/2007"
            self.assertEqual(run(rows,"milho2")["harvest"],rows[3][0])
        rows[3][0]="QUARTA SAFRA - 2006/2007"
        self.assertEqual(run(rows,"milho2")["reason"],"ambiguous_harvest")
        rows[3][0]="SEGUNDA SAFRA - 2006/2007"
        rows[1][0]="CUSTO DE PRODUÇÃO EFETIVOTESTE"
        self.assertEqual(run(rows,"milho2")["reason"],"missing_report_type")
        rows[1][0]="CUSTO DE PRODUÇÃO EFETIVO - AGRICULTURA EMPRESARIAL"
        rows[2][0]="MILHO"
        self.assertEqual(run(rows,"milho2")["reason"],"missing_technical_system")

    def test_local_review_details_preserve_quarantine(self):
        rows=modern()
        rows[7][2]=31
        result=run(rows)
        self.assertEqual(result["status"],"review")
        self.assertEqual(result["reason"],"inconsistent_unit_variavel")
        self.assertNotIn("costs",result)
        details=result["review_details"]
        self.assertEqual(details["cells"],{"brl_ha":"B8","brl_sc60kg":"C8"})
        self.assertEqual(details["productivity_cells"],["A6"])
        from decimal import Decimal
        self.assertEqual(Decimal(details["residual_brl_sc60kg"]),Decimal("-1"))
        self.assertEqual(Decimal(details["tolerance_brl_sc60kg"]),Decimal(".0201"))
        rows=modern()
        rows[9][1]="not numeric"
        self.assertEqual(run(rows)["review_details"],{"cell":"B10","value_type":"str"})
        rows=modern()
        rows[9][1]=None
        details=run(rows)["review_details"]
        self.assertEqual(details,{"row":10,"band_start":"B10","band_end":"B10","nonblank_cells":[]})
        rows=modern()
        rows.append(rows[-1][:])
        self.assertEqual(run(rows)["review_details"],{"layer":"total","matching_rows":[10,11]})
        rows=modern()
        rows[9][2]=50.02
        self.assertEqual(run(rows)["status"],"accepted_local")
        rows[9][2]=50.021
        self.assertEqual(run(rows)["status"],"review")

    def test_exact_60kg_header_and_other_units_stay_separate(self):
        for label in ("R$/60 kg", "CUSTO / 60KG", "CUSTO / SACO (JUTA) - 60 KG"):
            rows=modern()
            rows[6][2]=label
            self.assertEqual(run(rows)["status"],"accepted_local",label)
        for label,unit in (("CUSTO / 160 kg","other_cost_unit"),
                           ("CUSTO / 260 kg","other_cost_unit"),
                           ("CUSTO / 50 kg","sc50kg"),
                           ("R$/50 KG","sc50kg"),
                           ("(R$/T)","tonne"),
                           ("R$/sc","sack_mass_unspecified")):
            rows=modern()
            rows[6][2]=label
            result=run(rows)
            self.assertEqual(result["status"],"review",label)
            self.assertEqual(result["reason"],"unverified_cost_columns")
            self.assertIn({"cell":"C7","unit":unit},result["review_details"]["unit_headers"])
            self.assertNotIn("costs",result)

    def test_all_independent_layers_and_bands_are_reviewed(self):
        rows=modern()
        rows[7][2]=31
        rows[8][1]="bad ha"
        rows[8][2]="bad sack"
        rows.pop()
        result=run(rows)
        self.assertEqual(result["reason"],"inconsistent_unit_variavel")
        self.assertNotIn("costs",result)
        issues=result["review_issues"]
        self.assertEqual([x["reason"] for x in issues],
                         ["inconsistent_unit_variavel","non_numeric_cost",
                          "non_numeric_cost","missing_or_repeated_total"])
        self.assertEqual([x.get("unit") for x in issues],
                         [None,"brl_ha","brl_sc60kg",None])
        self.assertEqual(result["review_details"],issues[0]["details"])
        other=modern()
        other[6][2]="R$/T"
        summary=summarize_review_diagnostics([result,run(other),run(modern()),run([],"frango","Índice")])
        self.assertEqual(summary["cost_review_sheets"],1)
        self.assertEqual(summary["multi_issue_cost_sheets"],1)
        self.assertEqual(summary["reason_occurrences"]["non_numeric_cost"],2)
        self.assertEqual(summary["unverified_header_sheets_by_unit"],{"hectare":1,"tonne":1})
        self.assertEqual(summary["layer_occurrences"],{"variavel":1,"operacional":2,"total":1})
        self.assertNotIn("residual",str(summary))

    def test_explicit_productivity_in_separate_text_cell(self):
        rows=modern()
        rows[5]=["Produtividade ","","6000,00  KG/HA","","Ex-Ant"]
        r=run(rows)
        self.assertEqual(r["status"],"accepted_local")
        self.assertEqual(r["productivity_kg_ha"],"6000.00")
        self.assertEqual(r["productivity_unit_as_written"],"KG/HA")
        self.assertEqual(r["metadata_cells"]["productivity"],["A6","C6"])
        self.assertEqual(r["productivity_basis"],"explicit_per_hectare")
        rows[5][2]="6000,00 ha"
        self.assertEqual(run(rows)["reason"],"non_numeric_productivity")
        rows[5][2]="6000,00 kg/ha"
        rows[5][3]="t/ha"
        self.assertEqual(run(rows)["reason"],"ambiguous_productivity")
        rows=modern()
        rows[9][1]="5000,00"
        self.assertEqual(run(rows)["reason"],"non_numeric_cost")

    def test_native_tonne_preserves_unit_and_never_enters_sack_report(self):
        rows=modern()
        rows[1][0]="TRIGO - PLANTIO DIRETO"
        rows[5]=["Produtividade Média: 6,00 t/ha","Ex-Ant","","",""]
        rows[6][2]="(R$/T)"
        rows[7][2]=500
        rows[8][2]=666.67
        rows[9][2]=833.33
        def native():
            primary=run(rows,"trigo")
            self.assertEqual(primary["status"],"review")
            return normalize_tonne_sheet(rows,"test","trigo",URL,SHA,CUT,primary["status"])
        r=native()
        self.assertEqual(r["status"],"accepted_native_local")
        self.assertEqual(r["native_unit"],"BRL/t")
        self.assertEqual(r["productivity_kg_ha"],"6000.00")
        self.assertEqual(r["costs"]["total"]["brl_t"],"833.33")
        self.assertEqual(r["costs"]["total"]["cells"],{"brl_ha":"B10","brl_t":"C10"})
        self.assertNotIn("brl_sc60kg",r["costs"]["total"])
        report=native_tonne_report("trigo",URL,SHA,[r])
        self.assertEqual(report["schema"],"agrofinbr-conab-native-tonne-v1")
        self.assertNotIn("audit",report)
        self.assertNotIn("sheets",report)
        primary={"audit":{"source":"trigo","url":URL,"sha256":SHA,"worksheets":1},
                 "sheets":[run(rows,"trigo")]}
        self.assertEqual(validate_native(primary,report),1)
        import copy
        invalid=copy.deepcopy(report)
        invalid["worksheets"][0]["costs"]["total"]["brl_t"]="900"
        with self.assertRaises(ValueError):
            validate_native(primary,invalid)
        invalid=copy.deepcopy(report)
        invalid["worksheets"][0]["costs"]["total"]["brl_sc60kg"]="50"
        with self.assertRaises(ValueError):
            validate_native(primary,invalid)
        for productivity in (["Produtividade média:",6,"t/ha"],["Produtividade média:",6000,"kg/ha"],
                             ["Produtividade ","6,00 t/ha","Ex-Ant"]):
            rows[5]=productivity
            self.assertEqual(native()["status"],"accepted_native_local")
        rows[5]=["Produtividade média:",6,"sc/ha"]
        self.assertEqual(native()["reason"],"unknown_productivity_unit")
        rows[5]=["Produtividade média:",6,"t/ha"]
        rows[9][2]=833.36
        self.assertEqual(native()["reason"],"inconsistent_unit_total")
        rows[9][2]=833.33
        rows[6].insert(3,"R$/sc")
        self.assertEqual(native()["reason"],"unverified_cost_columns")
        self.assertEqual(normalize_tonne_sheet(modern(),"test","milho1",URL,SHA,CUT,"accepted_local")["status"],
                         "not_applicable")

    def test_native_wheat_split_participation_and_written_place(self):
        rows = legacy()
        rows[2][0] = "TRIGO - PLANTIO CONVENCIONAL"
        rows[3][0] = "SAFRA 2006"
        rows[4][0] = "BARREIRAS - BA"
        rows[7][1:3] = ["(R$/ha)", "(R$/t)"]
        rows[8][1:3] = ["", ""]
        for i, value in enumerate((333.33, 500, 666.67), start=9):
            rows[i][2] = value

        def native(name="Barreiras-BA-2006"):
            primary = run(rows, "trigo", name)
            self.assertEqual(primary["status"], "review")
            return normalize_tonne_sheet(rows, name, "trigo", URL, SHA, CUT, primary["status"])

        record = native()
        self.assertEqual(record["status"], "accepted_native_local")
        self.assertEqual(record["municipality"], "BARREIRAS")
        self.assertEqual(record["metadata_cells"]["location"], "A5")
        self.assertEqual(record["column_headers"], {"brl_ha": "B8", "brl_t": "C8"})
        for name in ("Outro-BA-2006", "Barreiras-PR-2006", "Barreiras-BA-2007"):
            self.assertEqual(native(name)["reason"], "missing_location")
        rows[4][0] = "BARREIRAS/OUTRO - BA"
        self.assertEqual(native()["reason"], "missing_location")
        rows[4][0] = "LOCAL: BARREIRAS-BA"
        rows[6][3] = ""
        self.assertEqual(native()["reason"], "unverified_cost_columns")
        rows[6][3] = "PARTICI-"
        rows[8][1:4] = ["(R$/ha)", "(R$/t)", "(R$/sc)"]
        rejected = native()
        self.assertEqual(rejected["review_details"]["rejection_causes"],
                         ["monetary_headers_on_multiple_rows"])
        self.assertNotIn("costs", rejected)

    def test_three_unit_wheat_uses_native_tonne_column_only(self):
        from copy import deepcopy

        rows = legacy()
        rows[0] = ["", "Unidade de produto:", 1000, "", "kg"]
        rows[2][0] = "TRIGO - PLANTIO CONVENCIONAL"
        rows[7] = ["DISCRIMINAÇÃO", "(R$/ha)", "(R$/t)", "", "PAÇÃO"]
        rows[8] = ["", "(R$/ha)", "(R$/t)", "(R$/sc)", "%"]
        for i, value in enumerate((333.33, 500, 666.67), start=9):
            rows[i][2:] = [value, 12, 100]

        def native():
            primary = run(rows, "trigo")
            self.assertEqual(primary["status"], "review")
            return normalize_tonne_sheet(rows, "test", "trigo", URL, SHA, CUT, primary["status"])

        record = native()
        self.assertEqual(record["excluded_sack_header"], "D9")
        self.assertEqual(record["column_headers"], {"brl_ha": "B9", "brl_t": "C9"})
        self.assertEqual(record["costs"]["total"]["cells"], {"brl_ha": "B12", "brl_t": "C12"})
        side = native_tonne_report("trigo", URL, SHA, [record])
        primary = {"audit": {"source": "trigo", "url": URL, "sha256": SHA, "worksheets": 1},
                   "sheets": [run(rows, "trigo")]}
        self.assertEqual(validate_native(primary, side), 1)
        for cells in ({"brl_ha": "B12", "brl_t": "D12"}, {"brl_ha": "B12", "brl_t": "C11"},
                      {"brl_ha": "B11", "brl_t": "C11"}, {"brl_ha": "B9", "brl_t": "C9"}):
            damaged = deepcopy(side)
            damaged["worksheets"][0]["costs"]["total"]["cells"] = cells
            with self.assertRaises(ValueError):
                validate_native(primary, damaged)

        rows[7][1:3] = ["", ""]
        self.assertEqual(native()["costs"], record["costs"])
        for i, j, replacement in ((0, 2, 60), (0, 4, "t"), (7, 2, "(R$/ha)"),
                                  (8, 3, "(R$/kg)"), (8, 4, ""), (11, 2, 12)):
            old = rows[i][j]
            rows[i][j] = replacement
            rejected = native()
            self.assertEqual(rejected["status"], "review")
            self.assertNotIn("costs", rejected)
            rows[i][j] = old

    def test_coffee_stage_and_livestock_disposition(self):
        rows=modern()
        rows[1][0]="AGRICULTURA EMPRESARIAL - CAFÉ - CULTIVO SEMI ADENSADO"
        self.assertEqual(run(rows,"arabica")["reason"],"coffee_stage_not_declared")
        rows[4][1]="Etapa de Cultivo: PRODUÇÃO"
        self.assertEqual(run(rows,"arabica")["cultivation_stage"],"PRODUÇÃO")
        self.assertEqual(run(rows,"frango")["reason"],"livestock_monthly_layout_not_normalized")
        self.assertEqual(run([],"frango","Índice")["status"],"index")

    def test_reconciliation_mismatch_classification_and_summary(self):
        tol = Decimal("0.0201")
        near_1x = classify_reconciliation_mismatch(Decimal("3005"), Decimal("30"), Decimal("100"), tol)
        self.assertEqual(near_1x, {
            "magnitude_band": "le_0.05",
            "tolerance_multiple_band": "le_5x",
            "factor_hint": "near_1x",
        })
        near_60x = classify_reconciliation_mismatch(Decimal("3000"), Decimal("1800"), Decimal("100"), tol)
        self.assertEqual(near_60x["magnitude_band"], "gt_10.00")
        self.assertEqual(near_60x["tolerance_multiple_band"], "gt_20x")
        self.assertEqual(near_60x["factor_hint"], "near_60x_or_1_60x")
        near_1000x = classify_reconciliation_mismatch(Decimal("3000"), Decimal("30000"), Decimal("100"), tol)
        self.assertEqual(near_1000x["factor_hint"], "near_1000x_or_1_1000x")
        zero_prod = classify_reconciliation_mismatch(Decimal("3000"), Decimal("0"), Decimal("100"), tol)
        self.assertEqual(zero_prod["factor_hint"], "zero_product_cost")

        rows = modern()
        rows[7][2] = 31
        result = run(rows)
        self.assertEqual(result["reason"], "inconsistent_unit_variavel")
        self.assertEqual(result["review_details"]["factor_hint"], "near_1x")
        summary = summarize_review_diagnostics([result])
        self.assertEqual(summary["reconciliation_magnitude_bands"], {"le_2.00": 1})
        self.assertEqual(summary["reconciliation_tolerance_multiples"], {"gt_20x": 1})
        self.assertEqual(summary["reconciliation_factor_hints"], {"near_1x": 1})
        self.assertNotIn("residual", str(summary))

    def test_productivity_pattern_classification_and_summary(self):
        samples = [
            ("2.500 a 3.000 kg/ha", "range_text"),
            ("6000,00kg/ha", "number_with_kg_ha_no_space"),
            ("6000,00 ha", "number_with_ha_only"),
            ("100 sc/ha", "number_with_sack_unit"),
            ("6000,00", "plain_decimal_text"),
            ("a definir", "non_numeric_text"),
            ("__unsupported_cell_type__", "unsupported_cell_type"),
            (123, "non_string_type"),
        ]
        for raw_val, expected in samples:
            with self.subTest(raw_val=raw_val):
                self.assertEqual(classify_productivity_pattern(raw_val), expected)

        rows = modern()
        rows[5] = ["Produtividade média:", "6000,00 ha", "kg/ha", "", ""]
        result = run(rows)
        self.assertEqual(result["reason"], "non_numeric_productivity")
        self.assertEqual(result["review_details"]["pattern"], "number_with_ha_only")
        summary = summarize_review_diagnostics([result])
        self.assertEqual(summary["productivity_review_patterns"], {"number_with_ha_only": 1})

    def test_header_rejection_causes_for_sack_and_native_tonne(self):
        sack_missing_mass = modern()
        sack_missing_mass[6][2] = "R$/SC"
        res_mass = run(sack_missing_mass)
        self.assertEqual(res_mass["reason"], "unverified_cost_columns")
        self.assertEqual(res_mass["review_details"]["rejection_causes"], ["sack_mass_not_declared"])

        missing_ha = modern()
        missing_ha[6][1] = "OUTRO"
        res_ha = run(missing_ha)
        self.assertEqual(res_ha["review_details"]["rejection_causes"], ["missing_hectare_column"])

        missing_part = modern()
        missing_part[6] = ["DISCRIMINAÇÃO", "CUSTO POR HA", "CUSTO / 60 kg", "OUTRO", "OUTRO"]
        res_part = run(missing_part)
        self.assertEqual(res_part["review_details"]["rejection_causes"], ["missing_participation_column"])

        extra_money = modern()
        extra_money[1][0] = "TRIGO - PLANTIO DIRETO"
        extra_money[5] = ["Produtividade Média: 6,00 t/ha", "Ex-Ant", "", "", ""]
        extra_money[6][2] = "(R$/T)"
        extra_money[6].insert(3, "R$/sc")
        res_tonne = normalize_tonne_sheet(extra_money, "test", "trigo", URL, SHA, CUT, "review")
        self.assertEqual(res_tonne["reason"], "unverified_cost_columns")
        self.assertEqual(res_tonne["review_details"]["rejection_causes"], ["extra_monetary_column_same_row"])

        multi = modern()
        multi.insert(7, list(multi[6]))
        causes = classify_header_rejection(multi, "sc60kg", [7, 8])
        self.assertEqual(causes, ["multiple_matching_header_rows"])

        summary = summarize_review_diagnostics([res_mass, res_tonne])
        self.assertEqual(summary["header_rejection_causes"], {
            "sack_mass_not_declared": 1,
            "extra_monetary_column_same_row": 1,
        })


if __name__=="__main__":
    unittest.main()
