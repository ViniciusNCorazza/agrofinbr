import unittest
from decimal import Decimal
from agrofinbr.market_intelligence import trade_ratio,slaughter_indicators,normalize_slaughter
from scripts.review_market_sources import normalize_csv

class TestIntelligence(unittest.TestCase):
    def test_ratio(self):
        d=["agrofinbr-market-v1",[["boi","MT","BRL/@","producer","weekly","conab_siagro",[["2026-01-02","300"],["2026-01-09","330"]]],["milho","MT","BRL/sc60kg","producer","weekly","conab_siagro",[["2026-01-02","50"],["2026-01-16","55"]]]]]
        self.assertEqual(trade_ratio(d,0,1,as_of="2026-02-01"),(("2026-01-02",Decimal("6")),))
        for col,val in [(1,"PR"),(2,"USD/t"),(3,"wholesale"),(4,"monthly"),(5,"deral")]:
            old=d[1][1][col];d[1][1][col]=val
            with self.assertRaises(ValueError):trade_ratio(d,0,1,as_of="2026-02-01")
            d[1][1][col]=old
    def test_cycle(self):
        d=["agrofinbr-slaughter-v1",[[f"{y}-Q{q}","100",str(c),"10"] for y,c in ((2024,30),(2025,20)) for q in range(1,5)]]
        result=slaughter_indicators(d,as_of="2026-01-01")[-1]
        self.assertEqual(result.share_pct,Decimal("30"))
        self.assertEqual(result.rolling_yoy_share_pp,Decimal("-10"))
        del d[1][5]
        self.assertIsNone(slaughter_indicators(d,as_of="2026-01-01")[-1].rolling_share_pct)
        d[1].append(["2026-Q1","100","20","10"])
        with self.assertRaises(ValueError):slaughter_indicators(d,as_of="2026-01-01")
    def test_csv(self):
        h=b"uf;semana;R$/arroba 15 kg\n";r=b"MT;2026-01-05;300,25\n"
        self.assertEqual(normalize_csv("boi",h+r,as_of="2026-01-10")[1][0][6],[["2026-01-05","300.25"]])
        for bad in (r+r,r.replace(b"01-05",b"01-06"),r.replace(b"MT",b"XX"),r.replace(b"300,25",b"0")):
            with self.assertRaises(ValueError):normalize_csv("boi",h+bad,as_of="2026-01-10")
