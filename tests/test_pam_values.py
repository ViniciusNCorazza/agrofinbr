"""SIDRA variable 215 in the offline dashboard, with no live requests."""
from collections import Counter
from pathlib import Path
import unittest
from unittest.mock import patch

from scripts import check_production_history as history


def synthetic_rows(table, level, cats, year0=None):
    if year0 is None:
        year0 = {1612: 1995, 74: 1995, 3940: 2013}[table]
    places = ["1"] if level == 1 else sorted(history.UF_CODES)
    return [{"NC": "Nível"}, *[
        {"NC": str(level), "D1C": geo, "D2C": "215", "D2N": "Valor da produção",
         "D3C": str(year), "D3N": str(year), "D4C": code, "D4N": history.TEMPORARY_FRUITS.get(code, ""), "MC": "40", "MN": "Mil Reais",
         "V": {year0: "...", year0+1: "-", year0+2: "0"}.get(year, str(year))}
        for code in cats for geo in places for year in range(2025, year0-1, -1)]]


class PamValuesTests(unittest.TestCase):
    def test_ipca_needs_complete_unique_months_in_reference_years(self):
        months = [[f"{year}-{month:02d}", "100.01"]
                  for year in range(1995, 2026) for month in range(1, 13)]
        tag = "agrofinbr-ipca-v1"
        real = history.annual_ipca([tag, [["1994-12", "99.00"], *months, ["2026-01", "101.00"]]])
        self.assertEqual(real, {str(y): 120012 for y in range(1995, 2026)})
        for incomplete in (months[1:], months[:-1], [months[1], *months[1:]], months[::-1],
                           [["1995-01", "0.00"], *months[1:]], [["1995-01", "1.001"], *months[1:]]):
            with self.assertRaises(ValueError):
                history.annual_ipca([tag, incomplete])

    @unittest.skipUnless((history.DOCS / "painel.html").exists(), "Requires the dashboard")
    def test_ipca_agrees_with_market(self):
        levels = history.annual_ipca(history.embedded("mercado", "PUBLIC_IPCA"))
        self.assertEqual(levels, history.embedded("painel", "PAM_IPCA"))
        self.assertEqual((levels["1995"], levels["2025"]), (1369397, 8761010))
        self.assertEqual(round(levels["2017"] / levels["1995"], 4), 4.2486)

    def test_full_collection_has_its_own_periods_and_preserves_markers(self):
        calls = []

        def fetch(url):
            self.assertRegex(url, r"^https://apisidra\.ibge\.gov\.br/values/t/"
                             r"(1612|1613)/n[13]/all/v/215/p/(1995|2001|2002)-2025/c8[12]/[0-9,]+$")
            calls.append(url)
            parts = url.split("/")
            table, level, cats = int(parts[5]), int(parts[6][1]), parts[-1].split(",")
            self.assertLessEqual(len(cats), 10)
            self.assertEqual(parts[-2], {1612: "c81", 1613: "c82"}[table])
            return synthetic_rows(table, level, cats, int(parts[-3][:4]))

        packed = history.collect_pam_values(fetch)
        self.assertEqual(len(calls), 22)
        self.assertEqual(len(set(calls)), 22)
        self.assertEqual(len(packed), 81)
        self.assertEqual(sum(len(v.split(",")) for states in packed.values() for v in states.values()), 66080)
        self.assertTrue(packed["2713"]["1"].startswith(",-,0,1998,"))
        self.assertTrue(packed["2748"]["43"].startswith(",-,0,1998,"))
        self.assertTrue(packed["2733"]["41"].startswith(",-,0,2004,"))
        self.assertTrue(packed["2723"]["31"].startswith(",-,0,2005,"))

    def test_melons_use_tonnes_only_from_2001(self):
        crops = {"2709": "Melancia", "2710": "Melão"}
        for tables in (history.TABLES, history.VALUE_TABLES):
            self.assertIn("/p/2001-2025/c81/2709,2710", history.query(1612, 3, list(crops), tables=tables))
            with self.assertRaisesRegex(ValueError, "comparable period"):
                history.query(1612, 1, ["2709", "2713"], tables=tables)
        rows = [{}, *[
            {"NC": "1", "D1C": "1", "D2C": var, "D2N": name, "D3C": str(y), "D3N": str(y),
             "D4C": code, "D4N": crop, "MC": mc, "MN": unit, "V": str(y)}
            for code, crop in crops.items() for y in range(2001, 2026) for var, mc, unit, name in
            (("216", "1006", "Hectares", "Área colhida"), ("214", "1017", "Toneladas", "Quantidade produzida"))]]
        result = history.normalize(rows, 1612, 1, list(crops))
        for code in crops:
            self.assertEqual(result[code]["1"][1], list(range(2001, 2026)))
        for bad in ({"D3C": "2000", "D3N": "2000"}, {"MN": "Mil frutos"},
                    {"D4N": "Melancia"}, {"MC": "1006"}, {"D2N": "Área colhida"}):
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                history.normalize(rows[:-1] + [dict(rows[-1], **bad)], 1612, 1, list(crops))

    @unittest.skipUnless((history.DOCS / "painel.html").exists(), "Requires the dashboard")
    def test_two_fruit_histories_share_dates_and_missing_markers(self):
        physical = history.embedded("painel", "PRODUCTION")
        prices = history.embedded("painel", "PAM_VALUES", unpack=False)
        for code, included in (("2709", 685), ("2710", 463)):
            self.assertEqual(set(physical[code]), history.UF_CODES | {"1"})
            count = 0
            for geo, (areas, tonnes) in physical[code].items():
                self.assertEqual(len(areas), 25)
                for area, qty, value in zip(areas, tonnes, prices[code][geo].split(","), strict=True):
                    if value == "-":
                        self.assertEqual((area, qty), ("-", "-"))
                    else:
                        self.assertGreater(min(area, qty, int(value)), 0)
                        count += 1
            self.assertEqual(count, included)
        self.assertEqual([v[0] for v in physical["2709"]["1"]], [77409, 1450324])
        self.assertEqual(prices["2709"]["1"].split(",")[0], "268717")
        self.assertEqual([v[-1] for v in physical["2710"]["24"]], [13254, 362378])
        self.assertEqual(prices["2710"]["24"].split(",")[-1], "727466")

    def test_perennial_batches_do_not_cross_unit_or_coffee_changes(self):
        self.assertEqual(set(history.PERENNIAL_FIRST), set(history.TABLES[1613][1]))
        self.assertEqual(Counter(history.PERENNIAL_FIRST.values()),
                         {1974: 9, 1981: 4, 1988: 3, 2001: 15, 2002: 7})
        for code, first in (("2748", 1974), ("2721", 1981), ("2725", 1988),
                            ("2720", 2001), ("2733", 2001), ("2723", 2002)):
            self.assertIn(f"/p/{first}-2025/", history.query(1613, 1, [code]))
            self.assertIn(f"/p/{max(1995, first)}-2025/",
                          history.query(1613, 1, [code], tables=history.VALUE_TABLES))
        for cats in (["2720", "2748"], ["2723", "2733"], ["2748", "2748"], ["2727"], []):
            with self.subTest(cats=cats), self.assertRaises(ValueError):
                history.query(1613, 1, cats)
        rows = [{}, *[
            {"NC": "1", "D1C": "1", "D2C": var, "D2N": name, "D3C": str(y), "D3N": str(y),
             "D4C": "2720", "MC": mc, "MN": unit, "V": str(y)}
            for y in range(2001, 2026) for var, mc, unit, name in
            (("216", "1006", "Hectares", "Área colhida"), ("214", "1017", "Toneladas", "Quantidade produzida"))]]
        self.assertEqual(history.normalize(rows, 1613, 1, ["2720"])["2720"]["1"][1][0], 2001)
        # The SIDRA API can say "Toneladas" even before 2001, when bananas used thousands of bunches.
        for bad in ({"D3C": "2000", "D3N": "2000"}, {"MC": "1006"}, {"D2N": "Área colhida"}):
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                history.normalize(rows[:-1] + [dict(rows[-1], **bad)], 1613, 1, ["2720"])

    def test_sidra_requires_a_complete_unique_grid_and_monetary_units(self):
        rows = synthetic_rows(1612, 1, ["2713"])

        def check(response):
            return history.normalize(response, 1612, 1, ["2713"], tables=history.VALUE_TABLES)

        self.assertEqual(check(rows)["2713"]["1"][0][:4], ["...", "-", 0, 1998])
        for response in (rows[:-1], rows + [rows[1]], rows[:-1] + [rows[1]], rows[:-1] + [{}]):
            with self.assertRaises(ValueError):
                check(response)
        for key, bad in (("MC", "24"), ("MN", "Reais"), ("NC", "3"), ("D1C", "31"), ("D2C", "214"),
                         ("D2N", "Produção"), ("D3C", "1994"), ("D3N", "1994"), ("D4C", "2733"),
                         *(("V", v) for v in ("", "X", "..", None, "-1", "0.0", "01", "1e3", "5\n"))):
            with self.subTest(field=key, bad=bad), self.assertRaises(ValueError):
                check(rows[:-1] + [dict(rows[-1], **{key: bad})])

    def test_duplicate_embedded_dimensions_are_rejected(self):
        raw = 'const PAM_VALUES={"2713":{"1":"1","1":"2"}};'
        with patch.object(Path, "read_text", return_value=raw), self.assertRaises(ValueError):
            history.embedded("painel", "PAM_VALUES", unpack=False)

    @unittest.skipUnless((history.DOCS / "painel.html").exists(), "Requires the dashboard")
    def test_reviewed_values_and_tamper_detection(self):
        data = history.embedded("painel", "PAM_VALUES", unpack=False)
        self.assertEqual(history.verify_pam_values(data), {"positive": 25548, "0": 25, "-": 25891, "...": 14616})
        self.assertEqual(data["2713"]["1"].split(",")[0], "3538796")
        self.assertEqual(data["2733"]["41"].split(",")[0], "69416")
        self.assertEqual(data["2748"]["43"].split(",")[0], "239019")
        self.assertEqual(data["2733"]["41"].split(",")[-1], "1185699")
        self.assertEqual(data["109179"]["24"].split(",")[2010-1995], "0")
        for bad in ({**data, "0000": {}}, {**data, "2713": {}}, {**data, "2713": {"1": "1"}}):
            with self.assertRaises(ValueError):
                history.verify_pam_values(bad)
        for vector in ("1", "bad," * 30 + "1", data["2713"]["1"].replace("3538796", "3538797")):
            with self.assertRaises(ValueError):
                history.verify_pam_values({**data, "2713": {**data["2713"], "1": vector}})
        with patch.object(history, "collect_pam_values", return_value={}), self.assertRaisesRegex(ValueError, "revisions"):
            history.check_pam_values(online=True)


class PpmValuesTests(unittest.TestCase):
    def test_collects_only_values_in_eight_disjoint_batches(self):
        calls, categories = [], set()

        def fetch(url):
            self.assertRegex(url, r"^https://apisidra\.ibge\.gov\.br/values/t/"
                             r"(74|3940)/n[13]/all/v/215/p/(1995|2013)-2025/c(80|654)/[0-9,]+$")
            parts = url.split("/")
            table, level, cats = int(parts[5]), int(parts[6][1]), parts[-1].split(",")
            self.assertEqual(parts[-3:-1], {74: ["1995-2025", "c80"], 3940: ["2013-2025", "c654"]}[table])
            self.assertLessEqual(len(cats), 10)
            calls.append(url)
            for code in cats:
                self.assertNotIn((level, code), categories)
                categories.add((level, code))
            return synthetic_rows(table, level, cats)

        packed = history.collect_ppm_values(fetch)
        self.assertEqual(len(calls), 8)
        self.assertEqual(set(packed), set(history.GOODS + history.AQUA))
        self.assertEqual(sum(len(v.split(",")) for states in packed.values() for v in states.values()), 13580)
        self.assertTrue(packed["2682"]["1"].startswith(",-,0,1998,"))
        self.assertTrue(packed["32886"]["41"].startswith(",-,0,2016,"))

    def test_rejects_duplicates_and_incompatible_dimensions(self):
        for table, code in ((74, "2682"), (3940, "32886")):
            rows = synthetic_rows(table, 1, [code])
            before = "2012" if table == 3940 else "1994"
            errors = ({"D2C": "106"}, {"D4C": "79366"}, {"D3C": before, "D3N": before},
                      {"D1C": "99"}, {"MN": "Milheiros"}, {"MC": "24"}, {"V": "-1"})
            invalid = [rows[1], {}] + [dict(rows[-1], **change) for change in errors]
            for replacement in invalid:
                with self.subTest(table=table, row=replacement), self.assertRaises(ValueError):
                    history.normalize(rows[:-1] + [replacement], table, 1, [code], tables=history.PPM_VALUE_TABLES)
        raw = 'const PPM_VALUES={"2682":{},"2682":{}};'
        with patch.object(Path, "read_text", return_value=raw), self.assertRaises(ValueError):
            history.embedded("painel", "PPM_VALUES", unpack=False)

    @unittest.skipUnless((history.DOCS / "painel.html").exists(), "Requires the dashboard")
    def test_reviewed_pairs_by_year_keep_original_zeros(self):
        values = history.embedded("painel", "PPM_VALUES", unpack=False)
        physical = history.embedded("painel", "PRODUCTION")
        self.assertEqual(history.verify_ppm_values(values), {"positive": 8753, "0": 23, "-": 4804})
        self.assertEqual(values["2682"]["1"].split(",")[0], "3981631")
        self.assertEqual(values["32886"]["1"].split(",")[-1], "588612")
        self.assertEqual((physical["2686"]["17"][0][-1], values["2686"]["17"].split(",")[-1]), (0, "1"))
        self.assertEqual((physical["32870"]["32"][0][-1], values["32870"]["32"].split(",")[-1]), (400, "0"))
        pairs = Counter()
        for code, states in values.items():
            for geo, vector in states.items():
                amounts = vector.split(",")
                quantities = physical[code][geo][0][-len(amounts):]
                for qty, amount in zip(quantities, amounts, strict=True):
                    if amount == "-":
                        self.assertEqual(qty, "-")
                    else:
                        pairs[qty > 0, int(amount) > 0] += 1
        self.assertEqual(pairs, {(True, True): 8752, (True, False): 21, (False, True): 1, (False, False): 2})

    @unittest.skipUnless((history.DOCS / "painel.html").exists(), "Requires the dashboard")
    def test_rejects_mismatched_vectors_and_revisions(self):
        data = history.embedded("painel", "PPM_VALUES", unpack=False)
        for code, raw, error in (("2682", "0," * 51 + "0", "period"),
                                 ("32886", "0," * 12 + "X", "Invalid"),
                                 ("32886", "0," * 12 + "1", "Unreviewed")):
            with self.assertRaisesRegex(ValueError, error):
                history.verify_ppm_values({**data, code: {**data[code], "1": raw}})
        with patch.object(history, "collect_ppm_values", return_value={}), self.assertRaisesRegex(ValueError, "revisions"):
            history.check_ppm_values(online=True)
