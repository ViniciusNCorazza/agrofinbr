import unittest
from decimal import Decimal as D
from agrofinbr import Activity, CostLayers, InternalTransfer, consolidate_farm


def example():
    return [Activity("graos", 240000, CostLayers(120000,20000,10000), 2),
            Activity("leite", 300000, CostLayers(180000,30000,20000), 3)]


class WholeFarmTests(unittest.TestCase):
    def test_consolidation_and_internal_elimination(self):
        r = consolidate_farm(example(), transfers=[InternalTransfer("graos","leite",40000)],
                             shared_costs=CostLayers(25000,15000,10000))
        self.assertEqual(r.external_revenue,540000)
        self.assertEqual(r.eliminated_internal_transfers,40000)
        self.assertEqual((r.coe,r.cot,r.ct),(325000,390000,430000))
        self.assertEqual((r.gross_margin,r.net_margin,r.economic_profit),(215000,150000,110000))
        a,b=r.activities
        self.assertEqual((a.revenue,b.revenue),(280000,300000))
        self.assertEqual(b.internal_input_cost,40000)
        self.assertEqual((a.allocated_coe,b.allocated_coe),(10000,15000))
        self.assertEqual(sum(x.economic_profit for x in r.activities),r.economic_profit)
        self.assertEqual(sum(x.coe for x in r.activities)-r.eliminated_internal_transfers,r.coe)

    def test_transfer_price_does_not_change_farm_profit(self):
        a = consolidate_farm(example())
        b = consolidate_farm(example(),transfers=[InternalTransfer("graos","leite",99999)])
        self.assertEqual(a.economic_profit,b.economic_profit)
        self.assertNotEqual(a.activities,b.activities)

    def test_rounding_and_ties_reconcile_exactly(self):
        rows=[Activity("a",0,CostLayers(0)),Activity("b",0,CostLayers(0)),Activity("c",0,CostLayers(0))]
        r=consolidate_farm(rows,shared_costs=CostLayers(".01",".02",".04"))
        self.assertEqual([x.allocated_coe for x in r.activities],[D(".01"),0,0])
        self.assertEqual([x.allocated_cot_additions for x in r.activities],[D(".01"),D(".01"),0])
        self.assertEqual(sum(x.ct for x in r.activities),D(".07"))
        self.assertIsNone(r.economic_margin_pct)

    def test_zero_weight(self):
        rows=[Activity("a",0,CostLayers(0),0),Activity("b",0,CostLayers(0),1)]
        r=consolidate_farm(rows,shared_costs=CostLayers(1))
        self.assertEqual(r.activities[0].allocated_coe,0)
        self.assertEqual(r.activities[1].allocated_coe,1)
        with self.assertRaises(ValueError):
            consolidate_farm(rows[:1],shared_costs=CostLayers(1))
        self.assertEqual(consolidate_farm(rows[:1]).coe,0)

    def test_invalid_inputs(self):
        for value in ("0.001",-1,"NaN",True,"1e16"):
            with self.assertRaises(ValueError): CostLayers(value)
        for code in ("", "a b", "=sum", "a"*33):
            with self.assertRaises(ValueError): Activity(code,0,CostLayers(0))
        for weight in (-1,True,1.5,1000000001):
            with self.assertRaises(ValueError): Activity("a",0,CostLayers(0),weight)
        with self.assertRaises(ValueError): InternalTransfer("a","a",1)
        with self.assertRaises(ValueError): consolidate_farm(example()+example())
        with self.assertRaises(ValueError): consolidate_farm([])
        with self.assertRaises(ValueError): consolidate_farm(example(),transfers=[InternalTransfer("a","leite",1)])
        with self.assertRaises(ValueError):
            consolidate_farm(example(),transfers=[InternalTransfer("graos","leite",1)]*2)

    def test_iterable_limit(self):
        with self.assertRaises(ValueError):
            consolidate_farm(Activity("a"+str(i),0,CostLayers(0)) for i in range(101))

    def test_seeded_reconciliation_many_cases(self):
        from random import Random
        rng = Random(42)
        for i in range(150):
            n = rng.randint(2, 20)
            money = lambda: D(rng.randint(0, 1000000)) / 100
            rows = [Activity("a"+str(j), money(), CostLayers(money(), money(), money()),
                             rng.randint(1, 20)) for j in range(n)]
            transfers = [InternalTransfer(rows[j].code, rows[j+1].code, money())
                         for j in range(n-1)]
            shared = CostLayers(money(), money(), money())
            r = consolidate_farm(rows, transfers=transfers, shared_costs=shared)
            self.assertEqual(sum(x.allocated_coe for x in r.activities),shared.coe)
            self.assertEqual(sum(x.allocated_cot_additions for x in r.activities),shared.cot_additions)
            self.assertEqual(sum(x.allocated_ct_additions for x in r.activities),shared.ct_additions)
            self.assertEqual(sum(x.revenue for x in r.activities)-r.eliminated_internal_transfers,r.external_revenue)
            for field in ("coe","cot","ct"):
                self.assertEqual(sum(getattr(x,field) for x in r.activities)-r.eliminated_internal_transfers,getattr(r,field))
            for field in ("gross_margin","net_margin","economic_profit"):
                self.assertEqual(sum(getattr(x,field) for x in r.activities),getattr(r,field))
