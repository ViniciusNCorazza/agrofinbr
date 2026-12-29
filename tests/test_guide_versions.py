"""Revision checks on the same embedded vectors that are used offline."""
from base64 import b64encode
from hashlib import sha256
import json
from pathlib import Path
import re
import unittest

from scripts.guide_versions import advance, embedded, verify


def replace(html, name, value):
    def csp(text):
        script = re.search(r"<script>(.*?)</script>", text, re.S)[1]
        return b64encode(sha256(script.encode()).digest()).decode()

    payload = json.dumps(value, ensure_ascii=False, separators=(",", ":"))
    result = re.sub(r"^ *const " + name + r"=.*?;$", f" const {name}={payload};", html, flags=re.M)
    return result.replace(csp(html), csp(result))


class TestGuideVersions(unittest.TestCase):
    def test_regional_and_price_update_preserves_the_december_22_edition(self):
        page = (Path(__file__).resolve().parents[1] / "docs/projeto.html").read_text(encoding="utf-8")
        _, _, history = editions = embedded(page, "EDITIONS")
        _, _, changed, added = next(entry for entry in history if entry[0] == "2026-12-22")
        self.assertEqual(added, ["melancia", "melao"])
        self.assertEqual(sum(value is None for value in changed.values()), 348)
        self.assertEqual(sum(value is not None for value in changed.values()), 14)
        self.assertEqual(changed["leite|conab_painel|PR|2026-11-30"], "2.67")
        self.assertEqual(changed["mandioca|conab_painel|RJ|2026-11-30"], "460.00")
        changed["milho|conab_painel|MG|2026-12-07"] = "57.00"
        with self.assertRaisesRegex(ValueError, "Historical"):
            verify(replace(page, "EDITIONS", editions))

    def test_expanded_crops_and_revised_quote(self):
        from scripts.guide_crops import KG_CROPS
        page = (Path(__file__).resolve().parents[1] / "docs/projeto.html").read_text(encoding="utf-8")
        _, _, history = editions = embedded(page, "EDITIONS")
        previous, _, changed, added = next(entry for entry in history if entry[0] == "2026-12-15")
        self.assertEqual(previous, "2026-12-15")
        self.assertEqual(changed, {"milho|conab_painel|MG|2026-12-07": "57.00"})
        self.assertEqual(added, sorted(set(KG_CROPS) - {"melancia", "melao"}))
        self.assertEqual(len(added), 51)
        added.append("tomate")
        with self.assertRaisesRegex(ValueError, "Invalid new PAM"):
            verify(replace(page, "EDITIONS", editions))
        added.pop()
        changed["tomate|pam|1|2025"] = None
        with self.assertRaisesRegex(ValueError, "Overlapping PAM"):
            verify(replace(page, "EDITIONS", editions))
        del changed["tomate|pam|1|2025"]
        added.remove("tomate")
        with self.assertRaisesRegex(ValueError, "Historical"):
            verify(replace(page, "EDITIONS", editions))

    def test_perennial_backfill_preserves_previous_guide_editions(self):
        page = (Path(__file__).resolve().parents[1] / "docs/projeto.html").read_text(encoding="utf-8")
        _, _, history = editions = embedded(page, "EDITIONS")
        _, _, changes = next(entry for entry in history if entry[0] == "2026-12-17")
        self.assertEqual(len(changes), 2727)
        self.assertTrue(all("|pam|" in key and value is None for key, value in changes.items()))
        self.assertIn("uva|pam|43|1974", changes)
        self.assertIn("laranja|pam|41|2001", changes)
        self.assertNotIn("laranja|pam|41|2000", changes)
        self.assertFalse(any(key.startswith(("cafe|", "canephora|")) for key in changes))
        del changes["uva|pam|43|1974"]
        with self.assertRaisesRegex(ValueError, "Historical"):
            verify(replace(page, "EDITIONS", editions))

    def test_reviewed_yield_and_weekly_additions(self):
        from scripts.check_production_history import guided_yields, panel_prices
        page = (Path(__file__).resolve().parents[1] / "docs/projeto.html").read_text(encoding="utf-8")
        self.assertEqual(embedded(page, "YIELDS"), guided_yields())
        self.assertEqual(embedded(page, "PANEL"), panel_prices())
        # The first transition only adds points. Null removes them on rollback.
        _, _, history = embedded(page, "EDITIONS")
        previous, _, changes = history[-1]
        self.assertEqual(previous, "2026-12-14")
        self.assertEqual(len(changes), 2003)
        self.assertTrue(all(v is None for v in changes.values()))
        self.assertIn("laranja|conab_painel|SE|2026-02-02", changes)
        self.assertNotIn("canola|pam|43|2024", changes)
        self.assertIn("canola|pam|43|2025", changes)

    def test_review_and_preserve_editions(self):
        page = (Path(__file__).resolve().parents[1] / "docs/projeto.html").read_text(encoding="utf-8")
        verify(page)
        panel = embedded(page, "PANEL")
        points = panel[1]["soja"]["PR"].split(",")
        index = panel[0].index("2026-12-07")
        self.assertEqual(points[index], "14040")
        points[index] = "14500"
        panel[1]["soja"]["PR"] = ",".join(points)
        revised = replace(page, "PANEL", panel)
        with self.assertRaisesRegex(ValueError, "Unversioned"):
            verify(revised)
        with self.assertRaisesRegex(ValueError, "Unordered"):
            advance(page, revised, embedded(page, "EDITIONS")[0])
        first, changes = advance(page, revised, "2099-01-01")
        key = "soja|conab_painel|PR|2026-12-07"
        self.assertEqual(changes, {key: "140.40"})
        del panel[1]["soja"]["PR"]
        second, removed = advance(first, replace(first, "PANEL", panel), "2099-01-02")
        self.assertEqual(removed[key], "145.00")
        verify(second)
        history = embedded(second, "EDITIONS")
        history[2][0][2][key] = "145.01"
        with self.assertRaisesRegex(ValueError, "Historical"):
            verify(replace(second, "EDITIONS", history))
        history[2].clear()
        with self.assertRaisesRegex(ValueError, "Missing original"):
            verify(replace(second, "EDITIONS", history))
