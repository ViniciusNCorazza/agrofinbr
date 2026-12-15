import unittest
import sys
from types import SimpleNamespace, ModuleType
from unittest.mock import patch
from decimal import Decimal as D
from agrofinbr import (summarize_market, market_json, parse_market_json,
                       fetch_cepea_market, normalized_market_csv)


def sample():
    return ["agrofinbr-market-v1",[["boi","MT","BRL/15kg","producer","weekly","conab_siagro",
            [["2026-09-25","325.11"],["2026-09-18","322.11"],["2026-10-02","329.33"]]]]]


class MarketTests(unittest.TestCase):
    def test_wholesale_units_stay_separate(self):
        text = ("\ufeffproduct;market;unit;kind;frequency;source;date;price\r\n"
                "couve_flor;Exemplo;BRL/un;wholesale;daily;local;2026-10-08;2,10\r\n"
                "couve_flor;Exemplo;BRL/dz;wholesale;daily;local;2026-10-08;20\r\n")
        day = "2026-10-08"
        data = normalized_market_csv(text, as_of=day)
        restored = parse_market_json(market_json(data, as_of=day), as_of=day)
        rows = summarize_market(restored, as_of=day)
        self.assertEqual([(s.unit, s.kind, s.latest) for s in rows],
                         [("BRL/un", "wholesale", D("2.10")), ("BRL/dz", "wholesale", D("20"))])

    def test_orange_mass_does_not_imply_package(self):
        text = ("product;market;unit;kind;frequency;source;date;price\n"
                "laranja_industria;PR;BRL/40.8kg;producer;monthly;deral;2026-11-30;90,1234\n"
                "laranja_industria;PR;BRL/cx40.8kg;producer;monthly;local;2026-11-30;92\n")
        day = "2026-12-15"
        data = normalized_market_csv(text, as_of=day)
        rows = summarize_market(data, as_of=day)
        self.assertEqual([(s.unit, s.latest) for s in rows],
                         [("BRL/40.8kg", D("90.1234")), ("BRL/cx40.8kg", D("92"))])

    def test_reference_and_roundtrip(self):
        d=sample()
        r=summarize_market(d,as_of="2026-12-08")[0]
        self.assertEqual(r.latest,D("329.33"))
        self.assertEqual(r.previous,D("325.11"))
        self.assertEqual(r.age_days,67)
        self.assertEqual(r.observations,3)
        self.assertEqual(r.minimum,D("322.11"))
        self.assertAlmostEqual(float(r.change_pct),(329.33/325.11-1)*100)
        self.assertEqual(parse_market_json(market_json(d,as_of="2026-12-08"),as_of="2026-12-08"),d)

    def test_missing_and_invalid(self):
        d=sample()
        d[1][0][6]=[["2026-10-02","329.33"]]
        self.assertIsNone(summarize_market(d,as_of="2026-12-08")[0].change_pct)
        for point in (["2026-12-09","12"],["2026-02-30","12"],["2026-10-02","1"],
                      ["2026-10-01","0"],["2026-10-01","NaN"],["2026-10-01",12]):
            d=sample()
            d[1][0][6].append(point)
            with self.assertRaises(ValueError):
                summarize_market(d,as_of="2026-12-08")
        with self.assertRaises(ValueError):
            parse_market_json('{"a":2}',as_of="2026-12-08")

    def test_mixed_series_not_blended(self):
        d=sample()
        d[1].append(["boi","SP","BRL/@","physical_indicator","daily","cepea",
                     [["2026-12-07","340.00"]]])
        rows=summarize_market(d,as_of="2026-12-08")
        self.assertEqual(len(rows),2)
        self.assertEqual(rows[0].latest,D("329.33"))
        self.assertEqual(rows[1].latest,D("340"))

    def test_explicit_cepea_adapter(self):
        with self.assertRaises(ValueError):
            fetch_cepea_market("boi","2026-01-01","2026-01-31")
        row=dict(data="2026-01-02",fonte="cepea",praca="SP",unidade="BRL/@",valor=D("310.25"))
        class Frame:
            def __len__(self): return 1
            def to_dict(self,orient): return [row]
        module=ModuleType("agrobr.sync")
        module.cepea=SimpleNamespace(indicador=lambda *a,**k: Frame())
        with patch.dict(sys.modules,{"agrobr":ModuleType("agrobr"),"agrobr.sync":module}):
            data=fetch_cepea_market("boi","2026-01-01","2026-01-31",noncommercial=True)
            self.assertEqual(data[1][0][6],[["2026-01-02","310.25"]])
            row["fonte"]="noticias_agricolas"
            with self.assertRaises(ValueError):
                fetch_cepea_market("boi","2026-01-01","2026-01-31",noncommercial=True)
