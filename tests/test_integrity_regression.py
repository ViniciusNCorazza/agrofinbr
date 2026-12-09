"""Deterministic property, malformed-input and cross-source regression checks."""
import json
import random
import unittest
from decimal import Decimal as D, ROUND_HALF_UP
from io import BytesIO
from unittest.mock import patch
from agrofinbr import (crop_cash_budget, credit_cash_budget, seasonal_credit,
                       seasonal_schedule_csv, parse_debt_schedule, budget_csv,
                       parse_budget_csv, cash_liquidity, CashMonth, crop_season,
                       normalized_market_csv, ipca_from_sidra, DataSourceError, sgs)
from agrofinbr.http import get_json
from agrofinbr.market import parse_market_json
from agrofinbr.project import parse_project_json
from scripts.review_market_sources import crosscheck


class IntegrityTests(unittest.TestCase):
    def test_seeded_3000_cash_budgets_and_roundtrips(self):
        rng = random.Random(20261208)
        for _ in range(3000):
            revenue, cost = (D(rng.randrange(0, 10**9))/100 for _ in range(2))
            first = rng.randint(1,12)
            last = rng.randint(first,12)
            receipt = rng.randint(1,12)
            rows = crop_cash_budget(revenue,cost,receipt,first,last)
            self.assertEqual(sum(m.receipts for m in rows),revenue)
            self.assertEqual(sum(m.operating_costs for m in rows),cost)
            self.assertEqual(parse_budget_csv(budget_csv(rows)),rows)
            r = cash_liquidity(rows, opening_cash=0)
            self.assertEqual(r.closing_cash,revenue-cost)
            self.assertEqual(r.minimum_cash,min([D(0)]+[m.closing_cash for m in r.rows]))
            for m in r.rows:
                self.assertEqual(m.closing_cash,m.opening_cash+m.net_cash_flow)

    def test_seeded_1000_crop_invariants(self):
        rng=random.Random(71)
        for _ in range(1000):
            area,yield_,price,cost=(rng.randint(1,10000) for _ in range(4))
            cot,ct=(rng.randint(0,1000) for _ in range(2))
            r=crop_season(area,yield_,price,cost,cot_additions_per_ha=cot,ct_additions_per_ha=ct,
                          yield_change_pct=-rng.randint(0,100),price_change_pct=-rng.randint(0,100),
                          coe_change_pct=rng.randint(0,100))
            self.assertEqual(r.base.total_revenue,D(area)*yield_*price)
            self.assertEqual(r.base.layers[-1].total_cost,D(area)*(cost+cot+ct))
            self.assertLessEqual(r.stress.layers[-1].margin_total,r.base.layers[-1].margin_total)
            self.assertEqual(r.change_in_economic_result,r.stress.layers[-1].margin_total-r.base.layers[-1].margin_total)

    def test_seeded_300_credit_export_reconciliation(self):
        rng=random.Random(92)
        for _ in range(300):
            principal=D(rng.randint(100,10**8))/100
            rate=D(rng.randrange(0,2500))/100
            first,interval,count=rng.randint(1,24),rng.choice([1,3,6,12]),rng.randint(1,10)
            month=rng.randint(1,12)
            report=seasonal_credit(principal,rate,first,interval,count,
                                   grace_interest=rng.choice(["monthly","at_first_payment"]))
            cash=credit_cash_budget(report,release_month=month,include_disbursement=True)
            dated=parse_debt_schedule(seasonal_schedule_csv(report,f"2026-{month:02d}",include_disbursement=True))
            self.assertEqual(sum(x[1] for x in dated),cash.debt_service_in_horizon+cash.debt_service_after_horizon)
            self.assertEqual(sum(x[2] for x in dated),principal)
            self.assertEqual(sum(x[1] for x in dated),
                             sum(x.payment.quantize(D(".01"),rounding=ROUND_HALF_UP) for x in report.payments))
            for m in range(month,13):
                i=m-month
                self.assertEqual(cash.months[m-1].debt_service,dated[i][1] if i<len(dated) else 0)

    def test_malformed_local_inputs(self):
        header="product;market;unit;kind;frequency;source;date;price\n"
        row="soja;PR;BRL/sc60kg;producer;weekly;local;2020-01-06;100"
        for bad in (row.replace(";100",";=1+1"),row.replace(";100",";NaN"),row.replace(";100",";1e3"),
                    row+"\x00",row+"\u2028"+row,row+"\r"+row,row+"\ud800",row+"\n"+row):
            with self.subTest(bad=repr(bad)),self.assertRaises(ValueError):
                normalized_market_csv(header+bad,as_of="2020-02-01")
        for parser in (parse_market_json,parse_project_json):
            for bad in ('{"a":1,"a":2}','[NaN]','[Infinity]','['*1100+']'*1100,'["\\ud800"]','["<script>"]'):
                with self.subTest(parser=parser.__name__,bad=bad[:12]),self.assertRaises(ValueError):
                    parser(bad)

    @patch("agrofinbr.http.build_opener")
    def test_duplicate_json_keys_rejected(self,build):
        build.return_value.open.return_value=BytesIO(b'[{"valor":"1","valor":"2"}]')
        with self.assertRaises(DataSourceError):
            get_json("https://api.bcb.gov.br/dados/serie/bcdata.sgs.432/dados")

    @patch("agrofinbr.bcb.get_json")
    def test_sgs_rejects_nonstring_numeric_fields(self,http):
        for value in (True,1.1,None,{"v":"1"}):
            http.return_value=[{"data":"01/01/2024","valor":value}]
            with self.assertRaises(DataSourceError):
                sgs(432,"2024-01-01","2024-01-02")

    def test_ipca_duplicate_missing_observation(self):
        h={"D1C":"Brasil (Código)","D2C":"Variável (Código)","D3C":"Mês (Código)"}
        row={"D1C":"1","D2C":"2266","D3C":"202001","V":"100"}
        with self.assertRaises(ValueError):
            ipca_from_sidra([h,dict(row,V="..."),row],as_of="2020-03-01")
        with self.assertRaises(ValueError):
            ipca_from_sidra([h,dict(row,D3C="199413"),row],as_of="2020-03-01")

    def test_cross_source_exact_scope_and_divergence(self):
        schema="agrofinbr-market-v1"
        snapshot=[schema,[["soja","PR","BRL/sc60kg","producer","weekly","conab_siagro",
                          [["2020-01-10","100"],["2020-01-17","100"]]]]]
        incoming=[schema,[["soja","PR","BRL/sc60kg","producer","weekly","conab_painel",
                           [["2020-01-06","100"],["2020-01-13","110"]]],
                          ["soja","PR","BRL/kg","producer","weekly","conab_painel",
                           [["2020-01-06","2"]]],
                          ["soja","PR","BRL/sc60kg","retail","weekly","conab_painel",
                           [["2020-01-06","999"]]]]]
        r=crosscheck(incoming,snapshot)
        self.assertEqual(r["overlaps"],2)
        self.assertEqual(r["over_5pct"],1)
        self.assertEqual(r["median_abs_pct"],5)
        self.assertEqual(r["max_abs_pct"],10)
        self.assertEqual(len(r["series"]),1)
