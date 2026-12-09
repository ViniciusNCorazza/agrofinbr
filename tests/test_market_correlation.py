"""Exact-interval correlation: synthetic, deterministic edge cases."""
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from datetime import date, timedelta
from decimal import Decimal as D
import agrofinbr
from agrofinbr import market_return_correlation

AS_OF="2026-12-08"

def dataset(x, y, *, skip=(), frequency="daily"):
    days=[(date(2026,1,1)+timedelta(days=i)).isoformat() for i in range(len(x))]
    return ["agrofinbr-market-v1",[
        ["milho","MG","BRL/sc60kg","producer",frequency,"local",[[d,str(v)] for d,v in zip(days,x)]],
        ["soja","MG","BRL/sc60kg","producer",frequency,"local",[[d,str(v)] for i,(d,v) in enumerate(zip(days,y)) if i not in skip]]
    ]]

def run(data,**kwargs):
    return market_return_correlation(data,0,1,as_of=AS_OF,**kwargs)

class ReturnCorrelationTests(unittest.TestCase):
    def setUp(self):
        self.x=[100,200,400,200]*3+[100]
        self.y=[100,200,100,200]*3+[100]

    def test_perfect_positive_negative_and_zero(self):
        for y,want in [([2*p for p in self.x],1),([40000//p for p in self.x],-1),(self.y,0)]:
            with self.subTest(want=want):
                result=run(dataset(self.x,y))
                self.assertEqual(result.matched_returns,12)
                self.assertAlmostEqual(float(result.coefficient),want)
                self.assertEqual(result.first_date,"2026-01-01")
                self.assertEqual(result.last_date,"2026-01-13")
                self.assertEqual(result.anchor_date,"2026-01-13")

    def test_constant_returns_and_short_window(self):
        self.assertIsNone(run(dataset(self.x,[100]*13)).coefficient)
        self.assertIsNone(run(dataset(self.x,[2**i for i in range(13)])).coefficient)
        result=run(dataset(self.x,self.y),days=11)
        self.assertEqual(result.matched_returns,11)
        self.assertIsNone(result.coefficient)
        self.assertEqual(run(dataset(self.x,self.y),days=12).matched_returns,12)

    def test_missing_interval_does_not_bridge(self):
        result=run(dataset(self.x,self.y,skip=(5,)))
        self.assertEqual(result.matched_returns,10)
        self.assertIsNone(result.coefficient)
        self.assertEqual(run(dataset(self.x,self.y,frequency="irregular")).matched_returns,0)

    def test_latest_shared_date_anchors_window(self):
        result=run(dataset(self.x,self.y,skip=(12,)),days=3)
        self.assertEqual(result.anchor_date,"2026-01-12")
        self.assertEqual(result.matched_returns,3)
        self.assertEqual(result.first_date,"2026-01-09")

    def test_incompatible_data_and_windows(self):
        for i,v in [(0,"milho"),(1,"SP"),(2,"USD/sc60kg"),(3,"retail"),(4,"weekly"),(5,"cepea")]:
            data=dataset(self.x,self.y)
            data[1][1][i]=v
            with self.subTest(field=i),self.assertRaises(ValueError):
                run(data)
        for days in (-1,True,1.5,36501):
            with self.subTest(days=days),self.assertRaises(ValueError):
                run(dataset(self.x,self.y),days=days)

    def test_market_correlation_cli_json_and_errors(self):
        env = {**os.environ, "PYTHONUTF8": "0"}
        env.setdefault("PYTHONPATH", str(Path(agrofinbr.__file__).resolve().parents[1]))
        env.pop("PYTHONIOENCODING", None)
        data = dataset(self.x, [2 * p for p in self.x])
        with tempfile.TemporaryDirectory() as tmpdir:
            market_path = Path(tmpdir) / "market.json"
            market_path.write_text(json.dumps(data), encoding="utf-8")

            ok_proc = subprocess.run(
                [sys.executable, "-m", "agrofinbr", "market-correlation", str(market_path), "0", "1", "--as-of", AS_OF],
                env=env, capture_output=True, timeout=15,
            )
            self.assertEqual(ok_proc.returncode, 0, ok_proc.stderr.decode("utf-8", "replace"))
            out = json.loads(ok_proc.stdout.decode("utf-8"))
            self.assertEqual(out["matched_returns"], 12)
            self.assertEqual(out["first_date"], "2026-01-01")
            self.assertEqual(out["last_date"], "2026-01-13")
            self.assertAlmostEqual(float(out["coefficient"]), 1.0)

            win_proc = subprocess.run(
                [sys.executable, "-m", "agrofinbr", "market-correlation", str(market_path), "0", "1", "--as-of", AS_OF, "--days", "11"],
                env=env, capture_output=True, timeout=15,
            )
            self.assertEqual(win_proc.returncode, 0, win_proc.stderr.decode("utf-8", "replace"))
            win_out = json.loads(win_proc.stdout.decode("utf-8"))
            self.assertEqual(win_out["matched_returns"], 11)
            self.assertIsNone(win_out["coefficient"])

            bad_idx = subprocess.run(
                [sys.executable, "-m", "agrofinbr", "market-correlation", str(market_path), "0", "9", "--as-of", AS_OF],
                env=env, capture_output=True, timeout=15,
            )
            self.assertNotEqual(bad_idx.returncode, 0)

if __name__=="__main__":
    unittest.main()
