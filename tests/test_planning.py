import unittest
from fractions import Fraction as Q
from itertools import combinations
from random import Random
from tempfile import TemporaryDirectory
from pathlib import Path
from contextlib import redirect_stdout
from io import StringIO
import json
from agrofinbr import PlanActivity,ResourceLimit,optimize_farm_plan,read_farm_plan
from agrofinbr.cli import main


class PlanningTests(unittest.TestCase):
    def test_exact_reference(self):
        acts=[PlanActivity("a",1200,100,[1,2000,3]),PlanActivity("b",800,100,[1,1000,5])]
        resources=[ResourceLimit("land",100),ResourceLimit("capital",120000),ResourceLimit("labor",450)]
        r=optimize_farm_plan(acts,resources)
        self.assertEqual(r.status,"optimal")
        self.assertEqual([x.units for x in r.allocations],[Q(150,7),Q(540,7)])
        self.assertEqual(r.objective_value,Q(612000,7))
        self.assertEqual(r.certified_upper_bound,r.objective_value)
        self.assertEqual([x.remaining for x in r.resources],[Q(10,7),0,0])
        self.assertEqual([x.shadow_value for x in r.resources],[0,Q(18,35),Q(400,7)])

    def test_minimums_negative_margin_and_caps(self):
        acts=[PlanActivity("a",-2,5,[1],2),PlanActivity("b",3,4,[1])]
        r=optimize_farm_plan(acts,[ResourceLimit("land",5)])
        self.assertEqual([x.units for x in r.allocations],[2,3])
        self.assertEqual(r.objective_value,5)
        r=optimize_farm_plan(acts,[ResourceLimit("land",1)])
        self.assertEqual(r.status,"infeasible_minimum")
        self.assertIsNone(r.objective_value)
        self.assertEqual(r.allocations,())
        self.assertEqual(r.shortfalls[0].shortfall,1)

    def test_zero_capacity_and_degeneracy(self):
        a=[PlanActivity("a",5,10,[1,0]),PlanActivity("b",5,10,[1,0]),
           PlanActivity("c",1,2,[0,0])]
        r=optimize_farm_plan(a,[ResourceLimit("land",0),ResourceLimit("labor",0)])
        self.assertEqual([x.units for x in r.allocations],[0,0,2])
        self.assertEqual(r.objective_value,2)
        r=optimize_farm_plan(a,[ResourceLimit("land",10),ResourceLimit("labor",0)])
        self.assertEqual(r.objective_value,52)
        self.assertEqual(r.allocations[0].units+r.allocations[1].units,10)

    def test_independent_two_dimensional_vertex_enumeration(self):
        rng=Random(173)
        for _ in range(100):
            # Independent exact geometry, not another invocation of simplex.
            capacities=[rng.randint(0,30) for _ in range(3)]
            coeff=[[rng.randint(0,6),rng.randint(0,6)] for _ in capacities]
            bounds=[rng.randint(0,12),rng.randint(0,12)]
            margins=[rng.randint(-5,15),rng.randint(-5,15)]
            constraints=[(Q(a),Q(b),Q(cap)) for (a,b),cap in zip(coeff,capacities)]
            constraints.extend([(Q(1),Q(0),Q(bounds[0])),(Q(0),Q(1),Q(bounds[1])),
                                (Q(-1),Q(0),Q(0)),(Q(0),Q(-1),Q(0))])
            vals=[]
            for (a,b,c),(d,e,f) in combinations(constraints,2):
                det=a*e-b*d
                if det==0:
                    continue
                x=(c*e-b*f)/det
                y=(a*f-c*d)/det
                if all(g*x+h*y<=k for g,h,k in constraints):
                    vals.append(margins[0]*x+margins[1]*y)
            acts=[PlanActivity("a",margins[0],bounds[0],[row[0] for row in coeff]),
                  PlanActivity("b",margins[1],bounds[1],[row[1] for row in coeff])]
            result=optimize_farm_plan(acts,[ResourceLimit("r"+str(i),v) for i,v in enumerate(capacities)])
            self.assertEqual(result.objective_value,max(vals))

    def test_eight_activities_and_exact_decimals(self):
        acts=[PlanActivity("a"+str(i),i+1,"1.25",["0.1"]) for i in range(8)]
        r=optimize_farm_plan(acts,[ResourceLimit("land","0.5")])
        self.assertEqual([a.units for a in r.allocations],[0,0,0,0,Q(5,4),Q(5,4),Q(5,4),Q(5,4)])
        self.assertEqual(r.objective_value,Q(65,2))
        self.assertEqual(r.resources[0].remaining,0)

    def test_validation(self):
        for v in (True,-1,"nan","1e10","0.0000001","9"*100,"0e-999999999999"):
            if v=="0e-999999999999":
                self.assertEqual(ResourceLimit("r",v).capacity,0)
            else:
                with self.assertRaises(ValueError): ResourceLimit("r",v)
        with self.assertRaises(ValueError): PlanActivity("a",1,1,[1],2)
        with self.assertRaises(ValueError): PlanActivity("a",1,1,[-1])
        with self.assertRaises(ValueError): optimize_farm_plan([PlanActivity("a",1,1,[])],[ResourceLimit("r",1)])
        with self.assertRaises(ValueError): optimize_farm_plan([PlanActivity("a",1,1,[1])]*2,[ResourceLimit("r",1)])
        with self.assertRaises(ValueError): optimize_farm_plan([],[])
        with self.assertRaises(ValueError): optimize_farm_plan([PlanActivity("a",1,1,[1])],[ResourceLimit("r",1)]*2)

    def test_cli(self):
        data={"activities":[{"code":"a","contribution_per_unit":"3.5","maximum_units":4,"requirements":[2]}],
              "resources":[{"code":"land","capacity":3}]}
        with TemporaryDirectory() as tmp:
            p=Path(tmp)/"plan.json";p.write_text(json.dumps(data),encoding="utf-8")
            self.assertEqual(read_farm_plan(p).objective_value,Q(21,4))
            with redirect_stdout(StringIO()) as out:
                self.assertEqual(main(["optimize-plan",str(p)]),0)
            self.assertEqual(json.loads(out.getvalue())["objective_value"],"21/4")

    def test_caller_decimal_precision_does_not_round_inputs(self):
        from decimal import localcontext
        with localcontext() as ctx:
            ctx.prec=3
            r=ResourceLimit("land","123456789.123456")
            self.assertEqual(r.capacity,Q(123456789123456,1000000))
            self.assertEqual(optimize_farm_plan([PlanActivity("a","1.234567",2,[1])],
                                               [ResourceLimit("r",2)]).objective_value,
                             Q(1234567,500000))
