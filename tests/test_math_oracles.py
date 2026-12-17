"""Independent exact-rational oracles, ambient-precision guards and edge tests."""
from datetime import date
from decimal import Decimal as D, localcontext
from fractions import Fraction
from pathlib import Path
from random import Random
import sys
import unittest
from unittest.mock import patch

from agrofinbr import (
    Activity,
    CashMonth,
    CostLayers,
    FeedIngredient,
    InternalTransfer,
    LandPayment,
    Observation,
    Scenario,
    SuccessionShare,
    capital_opportunity_cost,
    cash_liquidity,
    compare_land_payments,
    compare_machinery,
    compare_metric,
    compound_return,
    consolidate_farm,
    crop_season,
    dairy_budget,
    economic_budget,
    evaluate_investment,
    farm_budget,
    feed_budget,
    feedlot_budget,
    financing_schedule,
    compare_cost_to_price,
    compare_costs_to_market,
    cost_comparison_csv,
    cost_comparison_html,
    filter_cost_references,
    hedge_scenario,
    loan_payment,
    match_cost_prices,
    parse_cost_report,
    parse_debt_schedule,
    partial_budget,
    price_protection,
    productivity,
    real_return,
    reference_cost_scenario,
    rural_credit_year,
    scenario_html,
    seasonal_credit,
    straight_line_depreciation,
    stress_test,
    succession_scenario,
    yield_insurance,
)
from agrofinbr import regional as regional_mod
from agrofinbr import scenarios as scenarios_mod


def _frac_assert_close(testcase, actual, expected_fraction, rel_tol=D("1e-35")):
    with localcontext() as ctx:
        ctx.prec = 80
        expected = D(expected_fraction.numerator) / D(expected_fraction.denominator)
        if expected == 0:
            testcase.assertEqual(actual, 0)
        else:
            testcase.assertLessEqual(abs((actual - expected) / expected), rel_tol)


class MathOracleTests(unittest.TestCase):
    def test_compound_return_exact_fraction_and_tiny_rates(self):
        rng = Random(20261209)
        cases = [
            [],
            ["1e-30", "1e-30"],
            ["0.000001", "-0.000001", "0.000002"],
            [D("0.45")] * 388,  # 388-month IPCA-scale horizon
            ["25", "-100", "50"],
        ]
        for _ in range(150):
            length = rng.randint(1, 24)
            cases.append([D(rng.randrange(-5000, 10001)) / 100 for _ in range(length)])

        for series in cases:
            with self.subTest(n=len(series)):
                factor = Fraction(1)
                for item in series:
                    factor *= 1 + Fraction(D(str(item))) / 100
                expected = (factor - 1) * 100
                with localcontext() as ctx:
                    ctx.prec = 6
                    actual = compound_return(series)
                _frac_assert_close(self, actual, expected, rel_tol=D("1e-35"))

        for bad in ("12", b"12"):
            with self.assertRaises(ValueError):
                compound_return(bad)

    def test_ambient_low_precision_invariance_core_calculators(self):
        with localcontext() as ctx:
            ctx.prec = 6
            fb = farm_budget(1234567, "123.45", "78.90", "98765.43")
            prod = productivity(1234567, 13)
            lot = feedlot_budget(
                heads_placed=100, heads_sold=99, days=100, initial_weight_kg=360,
                daily_gain_kg="1.5", carcass_yield_pct=55, purchase_price_per_head=3000,
                feed_cost_per_head_day=12, other_cost_per_head_day=2, other_lot_cost=10000,
                sale_price_per_arroba=280, sale_deduction_pct=1, animal_days=9950,
            )
            milk = dairy_budget(
                days=30, average_lactating_cows=50, liters_produced=30000,
                liters_sold=29000, milk_price_per_liter="2.50", feed_cost=30000,
                other_cost=12000, fixed_cost=15000, other_revenue=2000,
            )
            stress = stress_test(1234567, "123.45", "78.90", "98765.43",
                                 [Scenario("Choque", quantity_change_pct="-15", price_change_pct="7")])

        _frac_assert_close(self, fb.margin_pct, Fraction(fb.operating_result) / Fraction(fb.revenue) * 100)
        _frac_assert_close(self, fb.break_even_price, Fraction(fb.total_cost) / 1234567)
        _frac_assert_close(self, prod, Fraction(1234567, 13))
        _frac_assert_close(self, lot.cost_per_sold_arroba, Fraction(lot.total_cost) / Fraction(lot.arrobas_sold))
        _frac_assert_close(self, milk.break_even_milk_price_per_liter, Fraction(55000, 29000))
        expected_stress_rev = Fraction(1234567) * Fraction(85, 100) * Fraction("123.45") * Fraction(107, 100)
        _frac_assert_close(self, stress[1].budget.revenue, expected_stress_rev)

    def test_investment_and_financing_algebraic_identities(self):
        flows = [-100000, 28000, 30000, 32000, 34000, 36000]
        inv = evaluate_investment(flows, 12)
        self.assertEqual(inv.irr_status, "ok")
        with localcontext() as ctx:
            ctx.prec = 40
            q = 1 / (1 + inv.internal_rate_of_return_pct / 100)
            npv_at_irr = sum((D(cf) * (q ** t) for t, cf in enumerate(flows)), D(0))
            self.assertLessEqual(abs(npv_at_irr), D("1e-24"))

        for method in ("PRICE", "SAC"):
            sched = financing_schedule(250000, "1.35", 36, method=method)
            with localcontext() as ctx:
                ctx.prec = 40
                self.assertEqual(sched.installments[-1].closing_balance, 0)
                total_amort = sum((row.amortization for row in sched.installments), D(0))
                self.assertLessEqual(abs(total_amort - sched.principal), D("1e-30"))
                r = sched.monthly_rate_pct / 100
                pv = sum((row.payment / ((1 + r) ** row.month) for row in sched.installments), D(0))
                self.assertLessEqual(abs(pv - sched.principal), D("1e-28"))
                if method == "PRICE":
                    payments = [row.payment for row in sched.installments]
                    self.assertLessEqual(max(payments) - min(payments), D("1e-30"))
                else:
                    amorts = [row.amortization for row in sched.installments]
                    self.assertLessEqual(max(amorts) - min(amorts), D("1e-30"))

    def test_economic_crop_machinery_leasing_wholefarm_succession_hedge_identities(self):
        econ = economic_budget(
            500000, 260000, administrative_expenses=30000, working_capital_interest=10000,
            depreciation=25000, management_remuneration=40000,
            own_fixed_capital_opportunity=15000, own_working_capital_opportunity=5000,
            land_opportunity=20000, quantity=5000,
        )
        self.assertEqual(econ.coe, 300000)
        self.assertEqual(econ.cot, 365000)
        self.assertEqual(econ.ct, 405000)
        self.assertEqual(econ.gross_margin, 200000)
        self.assertEqual(econ.net_margin, 135000)
        self.assertEqual(econ.economic_profit, 95000)

        season = crop_season(50, 60, 120, 4000, cot_additions_per_ha=500, ct_additions_per_ha=300)
        self.assertEqual(season.base.coverage, "covers_ct")
        self.assertEqual(season.base.layers[-1].total_cost, 240000)
        self.assertEqual(season.base.layers[-1].margin_total, 120000)

        mach = compare_machinery(
            300000, 60000, 10, 8, 500,
            annual_other_fixed_costs=5000, fuel_litres_per_hour=12, fuel_price_per_litre=6,
            repairs_per_hour=18, lubricants_per_hour=2, labor_per_hour=25,
            custom_cost_per_hour=300, custom_fixed_cost=2000,
        )
        self.assertIsNotNone(mach.equal_cost_hours)
        with localcontext() as ctx:
            ctx.prec = 40
            owned_at_cross = mach.ownership_fixed_cost + mach.equal_cost_hours * mach.ownership_variable_per_hour
            hired_at_cross = mach.custom_fixed_cost + mach.equal_cost_hours * mach.custom_cost_per_hour
            self.assertLessEqual(abs(owned_at_cross - hired_at_cross), D("1e-28"))

        land = compare_land_payments(
            100, 60, 120, 5000, target_per_ha=400,
            offers=[
                LandPayment("cash", "cash", 1500),
                LandPayment("bags", "product_units", 12),
                LandPayment("share", "revenue_share", 20),
            ],
        )
        self.assertEqual(land.available_for_land_per_ha, 1800)
        self.assertTrue(land.offers[0].meets_target)
        self.assertTrue(land.offers[1].meets_target)
        self.assertEqual(land.offers[2].payment_per_ha, 1440)

        wf_zero = consolidate_farm(
            [Activity("A", "100.00", CostLayers("40.00"), 1), Activity("B", "200.00", CostLayers("80.00"), 2)],
            shared_costs=CostLayers("10.00"),
        )
        wf_transfer = consolidate_farm(
            [Activity("A", "100.00", CostLayers("40.00"), 1), Activity("B", "200.00", CostLayers("80.00"), 2)],
            transfers=[InternalTransfer("A", "B", "55.55")],
            shared_costs=CostLayers("10.00"),
        )
        self.assertEqual(wf_zero.economic_profit, wf_transfer.economic_profit)
        self.assertEqual(sum(x.allocated_coe for x in wf_transfer.activities), D("10.00"))

        succ = succession_scenario(
            "300000.00", "700000.00", "200000.00", debt_due_now="50000.00",
            transfer_costs="20000.00", minimum_reserve="100000.00",
            shares=[SuccessionShare("S1", 3333, 5000), SuccessionShare("S2", 3333, 5000), SuccessionShare("S3", 3334, 0)],
        )
        self.assertEqual(sum(x.economic_allocation for x in succ.allocations), succ.allocatable_equity)

        h = hedge_scenario(
            "BGI", "sell", 3300, 2000, 3300, 100, -700000, 300, 270, -5,
            290, 6, 150, 120, 4000, 20, 200000, target=100000,
        )
        self.assertEqual(h.contracts, 6)
        self.assertEqual(h.protected_units, 1980)
        self.assertEqual(h.futures_result - h.unhedged_result, h.futures_adjustment)
        self.assertEqual(h.option_result - h.unhedged_result, h.option_net_payoff)

    def test_review_protocol_independent_reference_cases(self):
        # 1. Credit (docs/review-protocol.md)
        cred = seasonal_credit(120000, 10, 12, 12, 3)
        self.assertEqual([r.payment for r in cred.payments], [D(52000), D(48000), D(44000)])
        # 2. Yield insurance
        ins = yield_insurance(100, 60, 30, 100, 0, 80, 140, 200000, 10000, 0, covered_event=True)
        self.assertEqual(ins.guaranteed_yield, 48)
        self.assertEqual(ins.gross_indemnity, 252000)
        self.assertEqual(ins.indemnity, 200000)
        ins_uncovered = yield_insurance(100, 60, 30, 100, 0, 80, 140, 200000, 10000, 0, covered_event=False)
        self.assertEqual(ins_uncovered.indemnity, 0)
        # 3. Price protection
        prot = price_protection(4000, 110, 500000, 5000, 150, 120, 120, 0, futures_fees=1000)
        self.assertEqual(prot.physical_result, -60000)
        self.assertEqual(prot.futures_net_adjustment, 149000)
        self.assertEqual(prot.futures_result, 89000)
        self.assertTrue(prot.exceeds_actual_sales)
        # 4. Feed budget
        fb = feed_budget(
            [
                FeedIngredient(20, 30, 8, "0.25", 20),
                FeedIngredient(5, 90, 18, 2, 0),
            ],
            animal_days=1,
        )
        self.assertEqual(fb.purchased_as_fed_kg_per_head_day, 30)
        self.assertEqual(fb.dry_matter_kg_per_head_day, D("10.5"))
        self.assertEqual(fb.crude_protein_kg_per_head_day, D("1.29"))
        self.assertEqual(fb.cost_per_head_day, D("16.25"))
        # 5. Benchmark comparison
        cmp_ok = compare_metric("yield_kg_per_ha", "kg/ha", 3600, 3000)
        self.assertEqual(cmp_ok.absolute_difference, 600)
        self.assertEqual(cmp_ok.difference_pct, 20)
        cmp_none = compare_metric("yield_kg_per_ha", "kg/ha", 3600, None)
        self.assertIsNone(cmp_none.absolute_difference)

    def test_debt_schedule_rejects_bare_cr_nul_and_surrogates(self):
        valid = "mes,servico_divida,financiamentos_aportes\n2026-01,100.00,0.00\n"
        self.assertEqual(len(parse_debt_schedule(valid)), 1)
        for bad in (
            valid.replace("\n", "\r"),
            valid + "\x00",
            valid + "\ud800",
        ):
            with self.assertRaises(ValueError):
                parse_debt_schedule(bad)

    def test_scenario_html_includes_visual_legend_common_scale_and_zero_state(self):
        html = scenario_html(stress_test(1000, 120, 75, 20000))
        self.assertIn('id="chart-key"', html)
        self.assertIn("loss-sample", html)
        self.assertIn("zero-sample", html)
        self.assertIn('aria-describedby="chart-key chart-scale"', html)
        self.assertIn("Escala comum: -R$ 46.825,00 a R$ 46.825,00; zero no centro.", html)
        self.assertIn("script-src 'none'", html)

        zero_html = scenario_html(stress_test(0, 0, 0, 0, []))
        self.assertIn("Escala comum: -R$ 1,00 a R$ 1,00; zero no centro. Todos os resultados são zero.", zero_html)

    @unittest.skipUnless(
        (Path(__file__).resolve().parents[1] / "scripts" / "check_core_parity.py").is_file(),
        "checkout only",
    )
    def test_core_parity_verifiers_and_perturbation_rejection(self):
        scripts_dir = str(Path(__file__).resolve().parents[1] / "scripts")
        if scripts_dir not in sys.path:
            sys.path.insert(0, scripts_dir)
        import check_core_parity as parity

        def _f(v):
            return None if v is None else float(v)

        stress_rows = stress_test(1000, 120, 75, 20000)
        budget_payload = [
            {
                "name": row.scenario.name,
                "quantity": _f(row.quantity),
                "price": _f(row.price),
                "variable": _f(row.variable_cost_per_unit),
                "fixed": _f(row.fixed_cost),
                "revenue": _f(row.budget.revenue),
                "cost": _f(row.budget.total_cost),
                "result": _f(row.budget.operating_result),
                "margin": _f(row.budget.margin_pct),
                "breakEven": _f(row.budget.break_even_price),
                "difference": _f(row.change_from_base),
            }
            for row in stress_rows
        ]
        budget_payload.append({**budget_payload[3], "name": "Personalizado"})
        self.assertEqual(parity.verify_budget(budget_payload), 66)
        bad_budget = [{**budget_payload[0], "result": 0.0}, *budget_payload[1:]]
        with self.assertRaises(AssertionError):
            parity.verify_budget(bad_budget)

        beef = feedlot_budget(
            heads_placed=100, heads_sold=99, days=100, initial_weight_kg=360,
            daily_gain_kg=1.5, carcass_yield_pct=55, purchase_price_per_head=3000,
            feed_cost_per_head_day=12, other_cost_per_head_day=2, other_lot_cost=10000,
            sale_price_per_arroba=280, sale_deduction_pct=1, animal_days=9950,
        )
        dairy = dairy_budget(
            days=30, average_lactating_cows=50, liters_produced=30000,
            liters_sold=29000, milk_price_per_liter=2.5, feed_cost=30000,
            other_cost=12000, fixed_cost=15000, other_revenue=2000,
        )
        liv_payload = {
            "beef": {
                "weight": _f(beef.final_live_weight_kg_per_sold_head),
                "carcass": _f(beef.carcass_kg_per_sold_head),
                "arrobas": _f(beef.arrobas_sold),
                "exposure": beef.animal_days,
                "loss": _f(beef.loss_pct),
                "feed": _f(beef.feed_cost),
                "cost": _f(beef.total_cost),
                "gross": _f(beef.gross_revenue),
                "net": _f(beef.net_revenue),
                "result": _f(beef.operating_result),
                "perHead": _f(beef.result_per_placed_head),
                "margin": _f(beef.margin_pct_of_net_revenue),
                "costArroba": _f(beef.cost_per_sold_arroba),
                "breakEven": _f(beef.break_even_gross_price_per_arroba),
            },
            "dairy": {
                "perCow": _f(dairy.liters_produced_per_cow_day),
                "marketed": _f(dairy.marketed_pct),
                "soldPerDay": _f(dairy.liters_sold_per_day),
                "milkRevenue": _f(dairy.milk_revenue),
                "revenue": _f(dairy.total_revenue),
                "cost": _f(dairy.total_cost),
                "result": _f(dairy.operating_result),
                "margin": _f(dairy.margin_pct_of_total_revenue),
                "costLiter": _f(dairy.cost_per_liter_sold),
                "feedLiter": _f(dairy.feed_cost_per_liter_sold),
                "resultLiter": _f(dairy.result_per_liter_sold),
                "breakEven": _f(dairy.break_even_milk_price_per_liter),
            },
        }
        self.assertEqual(parity.verify_livestock(liv_payload), 26)
        with self.assertRaises(AssertionError):
            parity.verify_livestock({**liv_payload, "dairy": {**liv_payload["dairy"], "result": -1.0}})

        inv = evaluate_investment([-1000, 550, 605], 10)
        sac = financing_schedule(12000, 1, 12, "SAC")
        price = financing_schedule(12000, 1, 12, "PRICE")
        inv_payload = {
            "inv": {
                "npv": _f(inv.net_present_value),
                "irr": _f(inv.internal_rate_of_return_pct),
                "irrStatus": "Calculada",
                "payback": _f(inv.simple_payback_periods),
                "discountedPayback": _f(inv.discounted_payback_periods),
                "sustainedPayback": _f(inv.sustained_simple_payback_periods),
                "sustainedDiscountedPayback": _f(inv.sustained_discounted_payback_periods),
                "peakCashDeficit": _f(inv.peak_cash_deficit),
                "peakCashDeficitPeriod": inv.peak_cash_deficit_period,
                "total": _f(inv.final_cash_flow),
                "rows": [
                    {
                        "t": r.period,
                        "flow": _f(r.cash_flow),
                        "present": _f(r.discounted_cash_flow),
                        "cum": _f(r.cumulative_cash_flow),
                        "dcum": _f(r.cumulative_discounted_cash_flow),
                    }
                    for r in inv.rows
                ],
            },
            "sac": {
                "method": sac.method,
                "interest": _f(sac.total_interest),
                "total": _f(sac.total_paid),
                "rows": [
                    {
                        "month": r.month,
                        "opening": _f(r.opening_balance),
                        "amort": _f(r.amortization),
                        "interest": _f(r.interest),
                        "payment": _f(r.payment),
                        "closing": _f(r.closing_balance),
                    }
                    for r in sac.installments
                ],
            },
            "price": {
                "method": price.method,
                "interest": _f(price.total_interest),
                "total": _f(price.total_paid),
                "rows": [
                    {
                        "month": r.month,
                        "opening": _f(r.opening_balance),
                        "amort": _f(r.amortization),
                        "interest": _f(r.interest),
                        "payment": _f(r.payment),
                        "closing": _f(r.closing_balance),
                    }
                    for r in price.installments
                ],
            },
        }
        self.assertEqual(parity.verify_investment(inv_payload), 175)
        with self.assertRaises(AssertionError):
            parity.verify_investment({**inv_payload, "price": {**inv_payload["price"], "total": 0.0}})

    def test_all_public_decimal_modules_ambient_prec6_invariance_and_signed_zero_display(self):
        def _run_suite():
            obs_o = [Observation(series=20701, date=date(2024, m, 1), value=D("12345.67"), unit="BRL million") for m in range(1, 13)]
            obs_b = [Observation(series=20609, date=date(2024, m, 1), value=D("234567.89"), unit="BRL million") for m in range(1, 13)]
            with patch("agrofinbr.credit.sgs", side_effect=[obs_o, obs_b]):
                rc = rural_credit_year(2024)
            return {
                "rural_credit": rc.total_originations_brl_million,
                "real_return": real_return("12.345678", "4.567891"),
                "loan_payment": loan_payment("123456.78", "1.2345", 36),
                "crop": crop_season("123.45", "61.23", "123.45", "4321.56").base.total_revenue,
                "econ": economic_budget("123456.78", "76543.21", depreciation="1234.56").economic_profit,
                "partial": partial_budget("12345.67", "2345.67", "3456.78", "456.78").incremental_result,
                "dep": straight_line_depreciation("123456.78", "12345.67", 10),
                "cap": capital_opportunity_cost("123456.78", "8.75"),
                "inv": evaluate_investment([-123456.78, 54321.12, 65432.23, 76543.34], "9.5").net_present_value,
                "fin": financing_schedule("123456.78", "1.25", 24, "PRICE").total_interest,
                "seas": seasonal_credit("123456.78", "11.25", 12, 12, 3).total_interest,
                "cash": cash_liquidity([CashMonth(D("12345.67"), D("9876.54")) for _ in range(12)], "54321.12").closing_cash,
                "wf": consolidate_farm([Activity("A", "123456.78", CostLayers("76543.21"), 1)]).economic_profit,
                "mach": compare_machinery("345678.90", "45678.90", 10, "8.5", 500, custom_cost_per_hour="312.45").ownership_annual_cost,
                "land": compare_land_payments("123.45", "62.5", "124.50", "4321.12", offers=[LandPayment("c", "cash", "1234.56")]).available_for_land_per_ha,
                "hedge": hedge_scenario("BGI", "sell", 3300, 2000, 3300, 100, -700000, 300, 270, -5, 290, 6, 150, 120, 4000, 20, 200000).futures_result,
                "succ": succession_scenario("300000.01", "700000.02", "200000.03", debt_due_now=0, transfer_costs=0, shares=[SuccessionShare("A", 5000, 5000), SuccessionShare("B", 5000, 5000)]).net_equity_after_costs,
            }

        expected = _run_suite()
        with localcontext() as ctx:
            ctx.prec = 6
            low_prec = _run_suite()
        self.assertEqual(expected["rural_credit"], D("148148.04"))
        self.assertEqual(expected, low_prec)

        for zero_like in (D("-0"), D("-0.001")):
            self.assertEqual(regional_mod._display(zero_like), "0,00")
            self.assertEqual(scenarios_mod._display(zero_like), "0,00")

    def test_cost_reference_exact_fraction_oracle_and_prec6_invariance(self):
        sha = "a" * 64
        url = (
            "https://www.gov.br/conab/pt-br/atuacao/informacoes-agropecuarias/"
            "custos-de-producao/arquivos-custo-de-producao/agricolas/oracle.xls/@@download/file"
        )
        prod_kg = D("6123.45")
        var_ha = D("2345.67")
        op_ha = D("3456.78")
        tot_ha = D("4567.89")
        with localcontext() as ctx:
            ctx.prec = 40
            sacks_ha = prod_kg / 60
            var_sc = (var_ha / sacks_ha).quantize(D("0.01"))
            op_sc = (op_ha / sacks_ha).quantize(D("0.01"))
            tot_sc = (tot_ha / sacks_ha).quantize(D("0.01"))
        cost_json = (
            '{"audit":{"source":"milho1","sha256":"' + sha + '","url":"' + url + '",'
            '"worksheets":1,"counts":{"accepted_local":1,"review":0,"index":0}},"sheets":[{'
            '"sheet":"o","status":"accepted_local","source_group":"milho1","source_url":"' + url + '",'
            '"source_sha256":"' + sha + '","municipality":"Carira","uf":"SE","harvest":"3ª SAFRA - 2024/24",'
            '"reference_month":"2024-03","productivity_kg_ha":"' + str(prod_kg) + '",'
            '"technical_description":["Plantio direto"],"crop_description":["MILHO"],'
            '"calculation_basis":["Ex-Ant"],"report_type":["Estimado"],"cultivation_stage":null,'
            '"productivity_basis":"explicit_per_hectare","costs":{'
            '"variavel":{"brl_ha":"' + str(var_ha) + '","brl_sc60kg":"' + str(var_sc) + '","cells":{"brl_ha":"B8","brl_sc60kg":"C8"}},'
            '"operacional":{"brl_ha":"' + str(op_ha) + '","brl_sc60kg":"' + str(op_sc) + '","cells":{"brl_ha":"B9","brl_sc60kg":"C9"}},'
            '"total":{"brl_ha":"' + str(tot_ha) + '","brl_sc60kg":"' + str(tot_sc) + '","cells":{"brl_ha":"B10","brl_sc60kg":"C10"}}'
            '}}]}'
        )
        market = [
            "agrofinbr-market-v1",
            [["milho", "Carira - SE", "BRL/sc60kg", "producer", "monthly", "local", [["2024-03-01", "51.23"]]]],
        ]

        def _compute():
            ref = parse_cost_report(cost_json, as_of="2026-12-09").accepted[0]
            matches = match_cost_prices(ref, market, as_of="2026-12-09")
            cmp = compare_cost_to_price(ref, matches[0], commercial_compatibility_confirmed=True)
            scen = reference_cost_scenario(ref, "17.35", "51.23")
            return cmp, scen

        expected_cmp, expected_scen = _compute()
        with localcontext() as ctx:
            ctx.prec = 6
            low_cmp, low_scen = _compute()
        self.assertEqual(expected_cmp, low_cmp)
        self.assertEqual(expected_scen, low_scen)

        p = Fraction("51.23")
        f_tot_sc = Fraction(tot_sc)
        _frac_assert_close(self, expected_cmp.spread_over_total, p - f_tot_sc)
        _frac_assert_close(self, expected_cmp.price_to_total_pct, p / f_tot_sc * 100)
        f_qty = Fraction("17.35") * Fraction(prod_kg) / 60
        f_tot_cost = Fraction("17.35") * Fraction(tot_ha)
        _frac_assert_close(self, expected_scen.quantity_sc60kg, f_qty)
        _frac_assert_close(self, expected_scen.break_even_price_brl_sc60kg, f_tot_cost / f_qty)
        _frac_assert_close(self, expected_scen.break_even_yield_sc60kg_ha, Fraction(tot_ha) / p)
