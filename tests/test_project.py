import unittest
import json
from copy import deepcopy
from decimal import Decimal as D
from io import StringIO
from tempfile import TemporaryDirectory
from pathlib import Path
from contextlib import redirect_stdout
from agrofinbr import (analyze_project, parse_project_json, project_json, read_project,
                       project_budget, parse_agrobr_conab_csv, budget_csv, parse_budget_csv)
from agrofinbr.cli import main

ZERO="0.00"
def component(code,scope,rows):
    return [code,scope,[[str(D(str(x)).quantize(D(".01"))) for x in row] for row in rows]]

def sample():
    a=component("safra_1","activity",[(900000 if i==5 else 0,100000 if i<5 else 0,0,0,0,0) for i in range(12)])
    b=component("credito_1","credit",[(0,0,0,0,52000 if i==11 else 0,120000 if i==0 else 0) for i in range(12)])
    c=component("leite_1","activity",[(10000,6000,0,0,0,0)]*12)
    d=component("credito_2","credit",[(0,0,0,0,1000,10000 if i==0 else 0) for i in range(12)])
    return ["agrofinbr-project-v1",[
        ["2026-01","100000.00","10000.00","-20.00","15.00",[a,b,c,d]],
        ["2027-01","200000.00","10000.00","0.00","0.00",[]]],[]]


class ProjectTests(unittest.TestCase):
    def test_multiple_components(self):
        data=sample()
        r=analyze_project(data)
        base=r.periods[0].base
        self.assertEqual(base.receipts,1020000)
        self.assertEqual(base.operating_costs,572000)
        self.assertEqual(base.debt_service,64000)
        self.assertEqual(base.financing_inflows,130000)
        self.assertEqual(base.closing_cash,614000)
        self.assertEqual(base.minimum_cash,-255000)
        self.assertEqual(base.minimum_cash_month,5)
        self.assertEqual(r.periods[1].base.closing_cash,200000)
        self.assertEqual(parse_budget_csv(budget_csv(project_budget(data,"2026-01"))),
                         project_budget(data,"2026-01"))

    def test_save_restore_and_cli(self):
        data=sample()
        self.assertEqual(parse_project_json(project_json(data)),data)
        with TemporaryDirectory() as tmp:
            p=Path(tmp)/"projeto.json";p.write_text(project_json(data),encoding="utf-8")
            self.assertEqual(read_project(p),data)
            with redirect_stdout(StringIO()) as out:
                self.assertEqual(main(["project-report",str(p)]),0)
            self.assertEqual(D(json.loads(out.getvalue())["periods"][0]["base"]["closing_cash"]),614000)
            with redirect_stdout(StringIO()) as out:
                self.assertEqual(main(["project-budget",str(p),"2026-01"]),0)
            self.assertEqual(parse_budget_csv(out.getvalue()),project_budget(data,"2026-01"))

    def test_invalid_shapes_amounts_scopes(self):
        for bad in ("{}",'["agrofinbr-project-v1",[],[]]','["agrofinbr-project-v1",[[null]],[]]',"["*10000):
            with self.assertRaises(ValueError): parse_project_json(bad)
        for invalid in ("-1.00","1.001","=1+1","1e3","1000000000001.00",True):
            a=sample();a[1][0][5][0][2][0][0]=invalid
            with self.assertRaises(ValueError): analyze_project(a)
        a=sample();a[1][0][5][0][2][0][4]="1.00"
        with self.assertRaises(ValueError): analyze_project(a)
        a=sample();a[1][0][5].append(a[1][0][5][0])
        with self.assertRaises(ValueError): analyze_project(a)
        a=sample();a[1][1][0]="2026-01"
        with self.assertRaises(ValueError): analyze_project(a)

    def test_limit_and_same_scope(self):
        a=sample();a[1][0][5]=[component("a","activity",[(10**12,0,0,0,0,0)]*12),
                               component("b","activity",[(1,0,0,0,0,0)]*12)]
        with self.assertRaises(ValueError): analyze_project(a)
        a=sample();a[1][0][5][2][0]="atividade_2"
        self.assertEqual(analyze_project(a).periods[0].base.closing_cash,614000)

    def test_reference_contract(self):
        head="fonte,produto,safra,uf,produtividade,levantamento,data_publicacao\n"
        row="conab,soja,2025/26,MG,3600.5,12,2026-09-01\n"
        r=parse_agrobr_conab_csv(head+row)[0]
        self.assertEqual(r.yield_kg_ha,D("3600.5"))
        self.assertEqual(r.publication_date,"2026-09-01")
        self.assertEqual(r.source,"CONAB via agrobr")
        for text in (head+row+row,head+row.replace("3600.5","NaN"),
                     head+row.replace("2026-09-01",""),head+row.replace("2025/26","2025/25"),
                     head+row.replace("conab","cepea"),head+row.replace("MG","BR"),
                     head+row.replace("2026-09-01","2026-02-30")):
            with self.assertRaises(ValueError): parse_agrobr_conab_csv(text)
        a=sample();a[2]=[row.strip().split(",")]
        self.assertEqual(analyze_project(a).references,(r,))


    def test_optional_agrobr_contract(self):
        from unittest.mock import Mock, patch
        from types import ModuleType
        from datetime import date
        from agrofinbr import fetch_agrobr_conab, conab_reference_csv
        module=ModuleType("agrobr.sync")
        row={"fonte":"conab","produto":"soja","safra":"2025/26","uf":"MG",
             "produtividade":3600.5,"levantamento":12,"data_publicacao":date(2026,9,1)}
        class Frame:
            def __init__(self,rows): self.rows=rows
            def __len__(self): return len(self.rows)
            def to_dict(self,orient): return self.rows
        module.conab=Mock()
        module.conab.safras.return_value=Frame([row])
        with patch.dict("sys.modules",{"agrobr":ModuleType("agrobr"),"agrobr.sync":module}):
            r=fetch_agrobr_conab("soja","2025/26","MG",12)
            module.conab.safras.assert_called_once_with("soja",safra="2025/26",uf="MG",
                                                      levantamento=12,as_polars=False,return_meta=False)
            self.assertEqual(r.yield_kg_ha,D("3600.5"))
            self.assertEqual(parse_agrobr_conab_csv(conab_reference_csv((r,))),(r,))
            with redirect_stdout(StringIO()) as out:
                self.assertEqual(main(["agrobr-fetch-conab","soja","2025/26","MG","12","--csv"]),0)
            self.assertEqual(parse_agrobr_conab_csv(out.getvalue()),(r,))
            for bad in ([],[row,row],[{**row,"levantamento":11}],[{**row,"produtividade":float("nan")}],
                        [{**row,"data_publicacao":None}]):
                module.conab.safras.return_value=Frame(bad)
                with self.assertRaises(ValueError):
                    fetch_agrobr_conab("soja","2025/26","MG",12)
            with self.assertRaises(ValueError): fetch_agrobr_conab("soja","2025/26","MG",0)


    def test_v2_future_obligations_preserve_cash(self):
        old=sample()
        a=deepcopy(old)
        a[0]="agrofinbr-project-v2"
        for period in a[1]:
            for part in period[5]:
                part.append("")
        a[1][0][5][1][3]="92000.00"
        r=analyze_project(a).periods[0]
        self.assertEqual(r.known_future_debt_service,92000)
        self.assertEqual(r.unknown_future_debt_components,("credito_2",))
        self.assertEqual(r.base,analyze_project(old).periods[0].base)
        self.assertEqual(r.stress,analyze_project(old).periods[0].stress)
        self.assertEqual(analyze_project(old).periods[0].unknown_future_debt_components,
                         ("credito_1","credito_2"))
        self.assertEqual(parse_project_json(project_json(a)),a)
        a[1][0][5][3][3]="0.00"
        self.assertEqual(analyze_project(a).periods[0].unknown_future_debt_components,())
        self.assertEqual(analyze_project(a).periods[0].known_future_debt_service,92000)

    def test_v2_rejects_bad_future_amounts_and_mixed_schema(self):
        a=sample()
        a[0]="agrofinbr-project-v2"
        for p in a[1]:
            for part in p[5]:
                part.append("")
        for bad in ("-1.00","1.001","1.00\n","1e3","1000000000001.00",None,False):
            b=deepcopy(a);b[1][0][5][1][3]=bad
            with self.assertRaises(ValueError): analyze_project(b)
        b=deepcopy(a);b[1][0][5][0][3]="0.00"
        with self.assertRaises(ValueError): analyze_project(b)
        b=deepcopy(a);b[0]="agrofinbr-project-v1"
        with self.assertRaises(ValueError): analyze_project(b)
        b=deepcopy(a);b[1][0][5][1].pop()
        with self.assertRaises(ValueError): analyze_project(b)

    def test_project_cash_extreme_and_noncanonical(self):
        a=sample()
        a[1][0]=["2026-12","1000000000000.00","0.01","1000.00","-100.00",[
            component("fluxo","general",[(D("999999999999.99"),D(".01"),0,0,0,0)]*12)]]
        r=analyze_project(a).periods[0]
        self.assertEqual(r.base.closing_cash,D("12999999999999.76"))
        self.assertEqual(r.stress.closing_cash,D("132999999999998.68"))
        self.assertIsNone(r.stress.coverage_ratio)
        self.assertEqual(r.base.minimum_cash_month,0)
        for bad in ("1.00\n","1.00\r","1.00\u0000","１.００","1.0"," 1.00"):
            b=sample();b[1][0][1]=bad
            with self.assertRaises(ValueError): analyze_project(b)
