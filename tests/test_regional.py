import csv
import json
from dataclasses import replace
import unittest
from contextlib import redirect_stdout
from decimal import Decimal as D, ROUND_DOWN, localcontext
from io import StringIO
from unittest.mock import patch

from agrofinbr import regional_benchmark, SidraRow, DataSourceError, regional_csv, regional_html
from agrofinbr.cli import main


def row(var, year, value, unit, category="2713", code="31", name="Minas Gerais"):
    return SidraRow(None if value is None else D(value), "..." if value is None else str(value),
                    unit, {"D1C":code, "D1N":name, "D2C":var, "D3C":str(year), "D4C":category}, {})


def crops():
    return [row("216",2023,"100","Hectares"), row("214",2023,"300","Toneladas"),
            row("215",2023,"600","Mil Reais"), row("216",2024,"120","Hectares"),
            row("214",2024,"420","Toneladas"), row("215",2024,"840","Mil Reais")]


class RegionalTests(unittest.TestCase):
    @patch("agrofinbr.regional.sidra")
    def test_melon_pairs_stay_in_tonnes(self, source):
        for product, category, label in (("melon", "2710", "Melão"), ("watermelon", "2709", "Melancia")):
            with self.subTest(product=product):
                source.reset_mock()
                with self.assertRaisesRegex(ValueError, "2001/2002"):
                    regional_benchmark(product, "31", 2001)
                source.assert_not_called()
                source.return_value = [
                    row(var, year, value, unit, category)
                    for year in (2001, 2002)
                    for var, value, unit in (("216", "10", "Hectares"), ("214", "250", "Toneladas"),
                                             ("215", "125", "Mil Reais"))
                ]
                result = regional_benchmark(product, "31", 2002)
                self.assertTrue(result.source_url.endswith("/p/2001,2002/c81/" + category))
                self.assertEqual(result.indicators[3].current_value, 25000)
                self.assertIn(label, regional_html(result))
                source.return_value[1] = row("214", 2001, "250", "Mil frutos", category)
                with self.assertRaises(DataSourceError):
                    regional_benchmark(product, "31", 2002)

    @patch("agrofinbr.regional.sidra")
    def test_new_crop_without_previous_observation(self, source):
        from agrofinbr.regional import REGIONAL_PRODUCTS, _PRODUCTS
        self.assertEqual(set(REGIONAL_PRODUCTS), set(_PRODUCTS))
        source.return_value = [row(v, year, n, u, "83384")
                               for year, a, q, p in [(2024, None, None, None), (2025, "25", "40", "64")]
                               for v, n, u in [("216", a, "Hectares"), ("214", q, "Toneladas"),
                                               ("215", p, "Mil Reais")]]
        report = regional_benchmark("canola", "31", 2025)
        self.assertIn("Canola", regional_html(report))
        self.assertTrue(all(m.change_pct is None for m in report.indicators))
        self.assertEqual(report.indicators[3].current_value, 1600)

    def test_live_audit_batches_cover_every_crop_without_crossing_units(self):
        from scripts import check_regional_history as audit
        from collections import Counter

        with patch.object(audit, "audit_batch") as batch:
            audit.audit(1612, 81, audit._CROPS)
            audit.audit(1613, 82, audit._PERENNIALS)
        totals = Counter()
        seen = set()
        for call in batch.call_args_list:
            table, classification, products, first = call.args
            self.assertEqual(classification, {1612: 81, 1613: 82}[table])
            self.assertTrue(1 <= len(products) <= 10)
            self.assertTrue(seen.isdisjoint(products))
            seen.update(products)
            totals[table, first] += len(products)
        self.assertEqual(seen, set(audit._CROPS) | set(audit._PERENNIALS))
        self.assertEqual(totals, {(1612, 2000): 41, (1612, 2001): 2, (1613, 2000): 16,
                                  (1613, 2001): 15, (1613, 2002): 1, (1613, 2012): 6})

    @patch("agrofinbr.regional.sidra")
    def test_permanent_crop_pairs_and_category_guard(self, source):
        from agrofinbr.regional import _PERENNIALS
        for name, code in _PERENNIALS.items():
            with self.subTest(name=name):
                source.return_value = crops()
                with self.assertRaises(DataSourceError):
                    regional_benchmark(name, "31", 2024)
                for item in source.return_value:
                    item.fields["D4C"] = code
                r = regional_benchmark(name, "31", 2024)
                self.assertEqual((r.source_table, r.indicators[3].current_value), (1613, 3500))
                self.assertTrue(r.source_url.endswith("/c82/" + code))
                fruits = "2717 2720 2724 2730 2731 2733 2734 2735 2736 2737 2738 2739 2741 2742 2745".split()
                later = ("arabica", "canephora", "acai", "acerola", "cupuacu", "soursop")
                first = 2013 if name in later else 2003 if name == "coffee" else 2002 if code in fruits else 2001
                source.reset_mock()
                with self.assertRaises(ValueError):
                    regional_benchmark(name, "31", first - 1)
                source.assert_not_called()
                for item in source.return_value:
                    item.fields["D3C"] = str(first - (item.fields["D3C"] == "2023"))
                result = regional_benchmark(name, "31", first)
                self.assertTrue(result.source_url.endswith(f"/p/{first - 1},{first}/c82/{code}"))
                self.assertEqual(result.indicators[3].current_value, 3500)

    @patch("agrofinbr.regional.sidra")
    def test_pam_categories_are_not_interchangeable(self, source):
        categories = {"wheat": "2716", "rice": "2692", "cotton": "2689", "beans": "2702",
                      "sorghum": "2714", "castor": "2707", "cassava": "2708", "sugarcane": "2696"}
        for product, category in categories.items():
            with self.subTest(product=product):
                source.return_value = crops()
                with self.assertRaises(DataSourceError):
                    regional_benchmark(product, "31", 2024)
                for item in source.return_value:
                    item.fields["D4C"] = category
                report = regional_benchmark(product, "31", 2024)
                self.assertTrue(report.source_url.endswith("/c81/" + category))
                self.assertEqual(report.indicators[3].current_value, 3500)
                self.assertIn("kg/ha", regional_html(report))


    @patch("agrofinbr.regional.sidra")
    def test_crop_units_and_growth(self, source):
        source.return_value = list(reversed(crops()))
        r = regional_benchmark("soybean", "31", 2024)
        self.assertEqual(r.source_table, 1612)
        self.assertEqual(r.geography_name, "Minas Gerais")
        self.assertEqual(r.previous_year, 2023)
        self.assertEqual(r.current_year, 2024)
        self.assertEqual(source.call_args.args[0], "t/1612/n3/31/v/216,214,215/p/2023,2024/c81/2713")
        m = {x.metric:x for x in r.indicators}
        self.assertEqual(m["yield_kg_per_ha"].current_value, 3500)
        self.assertEqual(m["production_value_brl"].current_value, 840000)
        self.assertEqual(m["implied_value_brl_per_tonne"].current_value, 2000)
        self.assertEqual(m["production_tonnes"].change_pct, 40)
        self.assertEqual(m["production_value_brl_per_ha"].current_value, 7000)
        self.assertEqual(r.observations[-1].source_unit, "Mil Reais")

    @patch("agrofinbr.regional.sidra")
    def test_ratio_growth_and_display_ties(self, source):
        # PAM observations in hectares, tonnes and thousands of reais.
        cases = [
            ("cotton", "2689", "27", "Alagoas", 2013, (54, 8, 11), (72, 35, 42),
             "yield_kg_per_ha", "228.125", "228,13"),
            ("peanut", "2691", "21", "Maranhão", 2022, (152, 256, 536), (150, 246, 541),
             "yield_kg_per_ha", "-2.625", "-2,63"),
            ("melon", "2710", "15", "Pará", 2015, (7, 49, 32), (7, 49, 31),
             "implied_value_brl_per_tonne", "-3.125", "-3,13"),
        ]
        for product, category, code, name, year, old, new, metric, exact, shown in cases:
            with self.subTest(product=product):
                source.return_value = [
                    row(var, y, value, unit, category, code, name)
                    for y, values in ((year - 1, old), (year, new))
                    for var, value, unit in zip(("216", "214", "215"), values,
                                                ("Hectares", "Toneladas", "Mil Reais"))
                ]
                report = regional_benchmark(product, code, year)
                item = next(i for i in report.indicators if i.metric == metric)
                self.assertEqual(item.change_pct, D(exact))
                with localcontext() as ctx:
                    ctx.rounding = ROUND_DOWN
                    self.assertIn(f"<td>{shown}</td></tr>", regional_html(report))
                    self.assertEqual(ctx.rounding, ROUND_DOWN)
                rows = csv.DictReader(StringIO(regional_csv(report)))
                self.assertEqual(D(next(r for r in rows if r["metric"] == metric)["change_pct"]), D(exact))

    @patch("agrofinbr.regional.sidra")
    def test_unit_value_rounds_only_in_html(self, source):
        source.return_value = [row("216", y, 10, "Hectares") for y in (2023, 2024)]
        for y in (2023, 2024):
            source.return_value.extend([row("214", y, 64, "Toneladas"), row("215", y, 1, "Mil Reais")])
        report = regional_benchmark("soybean", "31", 2024)
        self.assertEqual(report.indicators[4].current_value, D("15.625"))
        self.assertIn("<td>15,63</td><td>15,63</td>", regional_html(report))

    @patch("agrofinbr.regional.sidra")
    def test_milk_scaling_and_municipality(self, source):
        source.return_value = [row(v,y,n,u,"2682","3106200","Belo Horizonte")
                               for y,q,m in ((2023,"10","25"),(2024,"12","36"))
                               for v,n,u in (("106",q,"Mil litros"),("215",m,"Mil Reais"))]
        r = regional_benchmark("milk", "3106200", 2024)
        self.assertIn("/n6/3106200/", r.source_url)
        m = {x.metric:x for x in r.indicators}
        self.assertEqual(m["production_litres"].current_value, 12000)
        self.assertEqual(m["production_value_brl"].current_value, 36000)
        self.assertEqual(m["implied_value_brl_per_litre"].current_value, 3)

    @patch("agrofinbr.regional.sidra")
    def test_brazil_cattle_and_zero_base(self, source):
        source.return_value = [row("105",2023,"0","Cabeças","2670","1","Brasil"),
                               row("105",2024,"10","Cabeças","2670","1","Brasil")]
        r = regional_benchmark("cattle", "1", 2024)
        self.assertIn("/n1/all/", r.source_url)
        self.assertEqual(r.indicators[0].current_value, 10)
        self.assertIsNone(r.indicators[0].change_pct)

    @patch("agrofinbr.regional.sidra")
    def test_missing_not_zero(self, source):
        values = crops()
        values[3] = row("216",2024,"0","Hectares")
        values[4] = row("214",2024,None,"Toneladas")
        source.return_value = values
        r = regional_benchmark("soybean", "31", 2024)
        m = {x.metric:x for x in r.indicators}
        self.assertEqual(m["harvested_area_ha"].current_value, 0)
        self.assertIsNone(m["production_tonnes"].current_value)
        self.assertIsNone(m["yield_kg_per_ha"].current_value)
        self.assertIsNone(m["implied_value_brl_per_tonne"].current_value)
        self.assertTrue(any(o.raw_value == "..." for o in r.observations))

    @patch("agrofinbr.regional.sidra")
    def test_source_schema_fails_closed(self, source):
        marker = replace(row("216", 2023, None, "Hectares"), raw_value="NaN")
        source.return_value = [marker] + crops()[1:]
        with self.assertRaises(DataSourceError):
            regional_benchmark("soybean", "31", 2024)
        for bad in (crops()[:-1], crops()+[crops()[0]],
                    [row("216",2023,"100","Toneladas")]+crops()[1:],
                    [row("216",2023,"100","Hectares","2711")]+crops()[1:],
                    [row("216",2023,"-1","Hectares")]+crops()[1:],
                    [row("216",2023,"100","Hectares",code="35")]+crops()[1:]):
            source.return_value = bad
            with self.assertRaises(DataSourceError):
                regional_benchmark("soybean","31",2024)

    @patch("agrofinbr.regional.sidra")
    def test_validation_before_network(self, source):
        for product, code, year in (("roasted_coffee","31",2024),("soybean","https://example.org",2024),
                                    ("corn","99",2024),("milk",31,2024),("cattle","1",True),
                                    ("soybean","31",1990)):
            with self.assertRaises(ValueError):
                regional_benchmark(product, code, year)
        source.assert_not_called()

    @patch("agrofinbr.regional.sidra", return_value=crops())
    def test_cli(self, source):
        with redirect_stdout(StringIO()) as out:
            self.assertEqual(main(["regional","soybean","31","2024"]),0)
        self.assertEqual(json.loads(out.getvalue())["source_table"],1612)

    @patch("agrofinbr.regional.sidra", return_value=crops())
    def test_report_exports(self, source):
        r = regional_benchmark("soybean", "31", 2024)
        rows = list(csv.DictReader(StringIO(regional_csv(r))))
        self.assertEqual(len(rows), 6)
        self.assertEqual(rows[0]["geography_name"], "Minas Gerais")
        self.assertEqual(rows[0]["source_table"], "1612")
        self.assertEqual(rows[1]["current_value"], "420")
        self.assertIn("/p/2023,2024/", rows[0]["source_url"])
        html = regional_html(r)
        self.assertIn("3.500,00", html)
        self.assertIn("Mil Reais", html)
        self.assertIn("Mil Reais", html)
        self.assertIn("script-src 'none'", html)
        self.assertNotIn("<script", html)
        with redirect_stdout(StringIO()) as out:
            self.assertEqual(main(["regional","soybean","31","2024","--csv"]),0)
        self.assertEqual(out.getvalue(), regional_csv(r))
        with redirect_stdout(StringIO()) as out:
            self.assertEqual(main(["regional","soybean","31","2024","--html"]),0)
        self.assertEqual(out.getvalue(), html)

    @patch("agrofinbr.regional.sidra", return_value=crops())
    def test_source_strings_cannot_inject_markup_or_formulas(self, source):
        r = regional_benchmark("soybean","31",2024)
        suspicious = '=SUM(1,2)<img src=x onerror=alert(1)>'
        obs = replace(r.observations[0], raw_value="<script>alert(1)</script>")
        modified = replace(r, geography_name=suspicious, observations=(obs, *r.observations[1:]))
        html = regional_html(modified)
        self.assertNotIn("<img", html)
        self.assertNotIn("<script", html)
        self.assertIn("&lt;script&gt;", html)
        rows = list(csv.DictReader(StringIO(regional_csv(modified))))
        self.assertEqual(rows[0]["geography_name"], "'" + suspicious)

    @patch("agrofinbr.regional.sidra")
    def test_excessive_source_number_rejected(self, source):
        source.return_value = [row("216",2023,"1e100000","Hectares")] + crops()[1:]
        with self.assertRaises(DataSourceError):
            regional_benchmark("soybean","31",2024)
