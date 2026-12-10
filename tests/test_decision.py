import unittest
from decimal import Decimal as D, localcontext
from agrofinbr import (yield_insurance, price_protection, FeedIngredient,
                       feed_budget, compare_metric, compare_regional_metric)
from agrofinbr.regional import RegionalReport, RegionalIndicator


class DecisionTests(unittest.TestCase):
    def insurance(self,actual=30,covered=True,cap=200000):
        return yield_insurance(100,60,actual,150,650000,80,140,cap,10000,20000,
                               covered_event=covered)

    def test_insurance_trigger_cap_and_premium(self):
        r=self.insurance()
        self.assertEqual(r.guaranteed_yield,48)
        self.assertEqual(r.gross_indemnity,252000)
        self.assertEqual(r.indemnity,200000)
        self.assertEqual(r.unprotected_result,-200000)
        self.assertEqual(r.protected_result,-20000)
        self.assertEqual(self.insurance(48).indemnity,0)
        self.assertEqual(self.insurance(30,False).protected_result,-220000)
        self.assertEqual(self.insurance(30,True,0).incremental_result,-20000)

    def test_hedge_and_excess(self):
        r=price_protection(4000,110,500000,5000,150,120,140,5,1000,500)
        self.assertEqual(r.physical_result,-60000)
        self.assertEqual(r.futures_result,89000)
        self.assertEqual(r.put_result,14500)
        self.assertEqual(r.final_basis,-10)
        self.assertTrue(r.exceeds_actual_sales)
        up=price_protection(4000,180,500000,4000,150,190,140,5)
        self.assertEqual(up.futures_net_adjustment,-160000)
        self.assertEqual(up.put_net_payoff,-20000)

    def test_feed_mass_and_cost(self):
        r=feed_budget([FeedIngredient(20,30,8,D(".25"),20),
                       FeedIngredient(5,90,18,2,0)],3000,60000)
        self.assertEqual(r.dry_matter_kg_per_head_day,D("10.5"))
        self.assertEqual(r.crude_protein_kg_per_head_day,D("1.29"))
        self.assertEqual(r.purchased_as_fed_kg_per_head_day,30)
        self.assertEqual(r.cost_per_head_day,D("16.25"))
        self.assertEqual(r.total_feed_cost,48750)
        self.assertEqual(r.feed_cost_per_output_unit,D(".8125"))
        self.assertIsNone(feed_budget([FeedIngredient(0,0,0,0)],1).crude_protein_pct_dm)

    def test_feed_rejects_invalid(self):
        for item in [FeedIngredient(1,0,10,1),FeedIngredient(1,101,10,1),
                     FeedIngredient(1,90,10,1,100),FeedIngredient(-1,90,10,1)]:
            with self.assertRaises(ValueError): feed_budget([item],1)
        with self.assertRaises(ValueError): feed_budget([],1)

    def test_benchmarks(self):
        x=compare_metric("yield_kg_per_ha","kg/ha",3600,3000)
        self.assertEqual(x.difference_pct,20)
        self.assertIsNone(compare_metric(x.metric,x.unit,0,0).difference_pct)
        self.assertIsNone(compare_metric(x.metric,x.unit,0,None).absolute_difference)
        r=RegionalReport("soybean","31","MG","UF",2023,2024,1612,"",(),
                         (RegionalIndicator(x.metric,x.unit,D(2900),D(3000),None),))
        self.assertEqual(compare_regional_metric(r,x.metric,3600),x)
        with self.assertRaises(ValueError): compare_metric(x.metric,"BRL/ha",1,1)

    def test_insurance_report_html_and_validation(self):
        from agrofinbr import insurance_report_html
        report = insurance_report_html(self.insurance(), title="Seguro Soja <Teste>")
        self.assertIn("default-src 'none'", report)
        self.assertIn("Seguro Soja &lt;Teste&gt;", report)
        self.assertIn("id=\"insurance-chart\"", report)
        self.assertIn("R$ 200.000,00", report)
        self.assertIn("-R$ 20.000,00", report)

        zero_case = yield_insurance(10, 50, 50, 100, 50000, 80, 100, 0, 0, 0, covered_event=True)
        zero_html = insurance_report_html(zero_case)
        self.assertIn("Todos os resultados são R$ 0,00.", zero_html)

        with self.assertRaises(TypeError):
            insurance_report_html("invalid")  # type: ignore[arg-type]
        with self.assertRaises(ValueError):
            insurance_report_html(self.insurance(), title="Linha\nQuebrada")

    def test_feed_budget_report_html_and_validation(self):
        from agrofinbr import feed_budget_report_html
        budget = feed_budget(
            [FeedIngredient(20, 30, 8, D(".25"), 20), FeedIngredient(5, 90, 18, 2, 0)],
            3000,
            60000,
        )
        report = feed_budget_report_html(budget, title="Dieta Lote <1>")
        self.assertIn("default-src 'none'", report)
        self.assertIn("Dieta Lote &lt;1&gt;", report)
        self.assertIn("R$ 48.750,00", report)
        self.assertIn("Ingrediente 1", report)
        self.assertIn("Ingrediente 2", report)

        no_output = feed_budget([FeedIngredient(0, 0, 0, 0)], 1, 0)
        na_html = feed_budget_report_html(no_output)
        self.assertEqual(na_html.count("Não aplicável"), 2)

        with self.assertRaises(TypeError):
            feed_budget_report_html("invalid")  # type: ignore[arg-type]
        with self.assertRaises(ValueError):
            feed_budget_report_html(budget, title="   ")
