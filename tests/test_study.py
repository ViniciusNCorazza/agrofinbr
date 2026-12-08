import json
import tempfile
import unittest
from contextlib import redirect_stdout, redirect_stderr
from copy import deepcopy
from io import StringIO
from pathlib import Path
from decimal import Decimal as D
from agrofinbr import (study_template, study_json, parse_study_json, parse_modules_json,
                       analyze_study, study_report_html, pack_study)
from agrofinbr.cli import main


class StudyTests(unittest.TestCase):
    def test_exact_reference_and_roundtrip(self):
        data = study_template()
        r = analyze_study(parse_study_json(study_json(data)))
        self.assertEqual(r.baseline, "base")
        base, alt = r.periods
        # Opening 10000 + 12*(2000-1000)=22000. Alternative +6000.
        self.assertEqual(base.base_closing_cash, 22000)
        self.assertEqual(alt.base_closing_cash, 28000)
        self.assertEqual(alt.delta_base_closing_vs_baseline, 6000)
        self.assertIsNone(base.base_coverage_ratio)
        self.assertEqual(r.modules[0].mean_operating_result, 25000)
        self.assertEqual(r.modules[1].mean_operating_result, 35000)
        self.assertEqual(r.modules[0].settlement_reserve_shortfall, 445000)
        self.assertEqual(r.modules[1].delta_settlement_shortfall_vs_baseline, 0)
        self.assertEqual(r, analyze_study(data))

    def test_optional_and_incomparable_target(self):
        data = study_template()
        data[2][1][2][2][2] = "999"
        r = analyze_study(data)
        self.assertIsNone(r.modules[1].delta_below_target_vs_baseline)
        data[2][1][2] = []
        r = analyze_study(data)
        self.assertIsNone(r.modules[1].loss_frequency)
        self.assertIsNone(r.modules[1].settlement_reserve_shortfall)
        self.assertEqual(r.periods[1].delta_base_closing_vs_baseline, 6000)

    def test_comparability_and_opening_cash(self):
        data = study_template()
        p = data[2][1][1][1][0]
        p[1],p[2],p[3] = "15000.00","7000.00","-30.00"
        data[2][1][2][3][0][5] = "30000"
        r = analyze_study(data)
        alt = r.periods[1]
        self.assertEqual(alt.delta_base_closing_vs_baseline,11000)
        self.assertEqual(alt.delta_net_cash_flow_vs_baseline,6000)
        self.assertFalse(alt.same_opening_cash)
        self.assertFalse(alt.same_stress_and_reserve)
        self.assertIsNone(alt.delta_stress_shortfall_vs_baseline)
        self.assertIsNone(r.modules[1].delta_settlement_shortfall_vs_baseline)
        html = study_report_html(r)
        self.assertIn("Premissas e comparabilidade",html)
        self.assertIn("Não comparável",html)

    def test_invalid_schema_and_alignment(self):
        for mutate in (
            lambda d: d.__setitem__(1,"missing"),
            lambda d: d[2][1].__setitem__(0,"base"),
            lambda d: d[2][1][1][1][0].__setitem__(0,"2027-01"),
            lambda d: d[2][1][2].__setitem__(1,"2027-01"),
            lambda d: d[2][1][2][2].__setitem__(0,"50001"),
            lambda d: d[2][1][2][2].__setitem__(0,1000),
            lambda d: d[2][1][2][3][1][0].__setitem__(1,"9000"),
        ):
            data = study_template()
            mutate(data)
            with self.assertRaises(ValueError):
                study_json(data)
        for raw in ('{"a":"b"}','[1]','[null]','a'*2097153):
            with self.assertRaises(ValueError):
                parse_study_json(raw)

    def test_work_bound(self):
        data = study_template()
        for case in data[2]:
            risk = case[2][2]
            risk[0] = "50000"
            original = risk[4][0]
            risk[4] = [[f"A{i}", *deepcopy(original[1:])] for i in range(20)]
        # Two cases are at the limit; add a third to exceed it without simulation.
        third = deepcopy(data[2][1])
        third[0] = "terceiro"
        data[2].append(third)
        with self.assertRaises(ValueError):
            study_json(data)

    def test_cli_pack_and_html(self):
        data = study_template()
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            files = []
            for code,cash,modules in data[2]:
                p,m = root/(code+".json"),root/(code+"-modules.json")
                p.write_text(json.dumps(cash),encoding="utf-8")
                m.write_text(json.dumps(modules),encoding="utf-8")
                files.append((code,str(p),str(m)))
                self.assertEqual(parse_modules_json(m.read_text()),modules)
            self.assertEqual(pack_study("base",files),data)
            dest = root/"study.json"
            dest.write_text(study_json(data),encoding="utf-8")
            for audience in ("producer","analyst"):
                with redirect_stdout(StringIO()) as out:
                    self.assertEqual(main(["study-report",str(dest),"--html","--audience",audience]),0)
                html=out.getvalue()
                for value in ("Estudo comparativo", "6.000,00", "445.000,00", "alternativa", "Content-Security-Policy"):
                    self.assertIn(value,html)
                self.assertNotIn("<script",html)
                self.assertNotIn("https://",html)
            with redirect_stdout(StringIO()) as out:
                args=["study-pack","--baseline","base"]
                for case in files:
                    args.extend(["--case",*case])
                self.assertEqual(main(args),0)
            self.assertEqual(parse_study_json(out.getvalue()),data)

    def test_standalone_report(self):
        report=analyze_study(study_template())
        self.assertIn("Questões para decidir",study_report_html(report,audience="producer"))
        self.assertIn("Capacidade de pagamento",study_report_html(report))
        with self.assertRaises(ValueError):
            study_report_html(report,audience="unknown")
