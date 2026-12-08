import json
import unittest
from contextlib import redirect_stdout
from decimal import Decimal as D
from io import StringIO
from unittest.mock import patch

from agrofinbr import regional_benchmark, SidraRow, DataSourceError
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
        for product, code, year in (("coffee","31",2024),("soybean","https://example.org",2024),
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
