import unittest
from decimal import Decimal, localcontext
from agrofinbr import (normalized_market_csv, real_prices, seasonal_profile,
                       ipca_from_sidra, b3_contract, summarize_market)


class HistoryTests(unittest.TestCase):
    def test_b3_and_csv(self):
        h="product;market;unit;kind;frequency;source;date;price\n"
        row="boi;BGIF27;BRL/@;future_settlement;daily;b3;2026-12-04;320,25\n"
        r=normalized_market_csv(h+row,as_of="2026-12-08")
        self.assertEqual(summarize_market(r,as_of="2026-12-08")[0].latest,Decimal("320.25"))
        self.assertEqual(b3_contract("BGIF27"),("BGI",2027,1))
        for bad in (row.replace("BGIF27","BGI"),row.replace("BRL/@","USD/t"),
                    row.replace("2026-12-04","2027-02-01"),row.replace("boi;","milho;"),
                    row.replace("daily","monthly"),row+row):
            with self.assertRaises(ValueError):
                normalized_market_csv(h+bad,as_of="2027-03-01")

    def test_b3_source_kind_symmetry_json_csv(self):
        from agrofinbr import parse_market_json, market_json
        import json
        base=["boi","BGIF27","BRL/@","future_settlement","daily","b3",
              [["2026-12-04","320.25"]]]
        day="2026-12-08"
        for idx,value in ((3,"producer"),(5,"local"),(5,"cepea"),
                          (4,"weekly"),(2,"BRL/kg"),(1,"BGI")):
            row=list(base)
            row[idx]=value
            with self.subTest(idx=idx,value=value):
                bundle=["agrofinbr-market-v1",[row]]
                csv="product;market;unit;kind;frequency;source;date;price\n"+";".join(row[:6]+row[6][0])+"\n"
                for action in (lambda: summarize_market(bundle,as_of=day),
                               lambda: market_json(bundle,as_of=day),
                               lambda: parse_market_json(json.dumps(bundle),as_of=day),
                               lambda: normalized_market_csv(csv,as_of=day)):
                    with self.assertRaises(ValueError):
                        action()
        self.assertEqual(summarize_market(["agrofinbr-market-v1",[base]],as_of=day)[0].kind,"future_settlement")
        physical=["boi","MT","BRL/@","producer","daily","local",base[6]]
        self.assertEqual(summarize_market(["agrofinbr-market-v1",[physical]],as_of=day)[0].kind,"producer")

    def test_season_and_real(self):
        pts=[[f"{y}-{m:02d}-01",str(m*factor)] for y,factor in [(2020,1),(2021,3)] for m in range(1,13)]
        pts.append(["2022-01-01","100000"])
        result=seasonal_profile(pts)
        self.assertEqual(result[0][1],2)
        self.assertAlmostEqual(float(result[0][2]),100/6.5)
        self.assertAlmostEqual(float(sum(x[2] for x in result)),1200)
        self.assertEqual(real_prices([["2020-01-01","50"],["2020-03-01","60"]],
                                    {"2020-01":"100","2020-02":"120"},"2020-02"),
                         [["2020-01-01",Decimal("60")],["2020-03-01",None]])

    def test_sidra(self):
        header={"D1C":"Brasil (Código)","D2C":"Variável (Código)","D3C":"Mês (Código)"}
        row={"D1C":"1","D2C":"2266","D3C":"202010","V":"5000.10"}
        self.assertEqual(ipca_from_sidra([header,row],as_of="2020-12-01"),
                         ["agrofinbr-ipca-v1",[["2020-10","5000.1"]]])
        with self.assertRaises(ValueError):
            ipca_from_sidra([header,row,row],as_of="2020-12-01")

    def test_sidra_download_requires_unit_and_level(self):
        from unittest.mock import patch
        from agrofinbr.market_history import download_ipca, SIDRA_URL
        with patch("agrofinbr.market_history.urlopen") as request:
            response = request.return_value.__enter__.return_value
            response.geturl.return_value = SIDRA_URL
            response.read.return_value = b'[{"NC":"level"}]'
            with self.assertRaisesRegex(ValueError, "unit"):
                download_ipca()

    def test_sidra_index_unit_and_precision(self):
        header = {"D1C": "Brasil (Código)", "D2C": "Variável (Código)",
                  "D3C": "Mês (Código)", "MC": "Unidade de Medida (Código)",
                  "NC": "Nível Territorial (Código)"}
        row = {"D1C": "1", "D2C": "2266", "D3C": "202611", "V": "7734.3300000000000",
               "MC": "30", "NC": "1"}
        with localcontext() as ctx:
            ctx.prec = 4
            self.assertEqual(ipca_from_sidra([header, row], as_of="2026-12-11")[1],
                             [["2026-11", "7734.33"]])
        for bad in (dict(row, MC="2"), dict(row, NC="3"), {k:v for k,v in row.items() if k!="MC"}):
            with self.assertRaisesRegex(ValueError, "metadata"):
                ipca_from_sidra([header, bad], as_of="2026-12-11")

    def test_deral_potato_units(self):
        from agrofinbr.market_history import deral_partitions
        data=deral_partitions("BATATA LISA",[["2023-06-30","80"],["2023-07-31","45"]])
        self.assertEqual([(r[2],r[6]) for r in data],[("BRL/50kg",[["2023-06-30","80"]]),("BRL/25kg",[["2023-07-31","45"]])])
        self.assertEqual(deral_partitions("CAFÉ EM COCO",[["2020-01-31","10"]])[0][2],"BRL/kg_renda")
        for row in data:
            self.assertEqual(summarize_market(["agrofinbr-market-v1",[row]],as_of="2026-12-08")[0].observations,1)
