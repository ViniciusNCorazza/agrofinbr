"""Repository-only integrity guard for published market archives and static HTML pages."""
import base64
from collections import Counter
from datetime import date
from decimal import Decimal
import hashlib
import json
from pathlib import Path
import re
import sys
import unittest
from urllib.parse import unquote, urlsplit

ROOT = Path(__file__).resolve().parents[1]
DOCS = ROOT / "docs"
SCRIPTS = ROOT / "scripts"
SCRIPT_RE = re.compile(r"<script>([\s\S]*?)</script>")


def _extract_js_json(html: str, name: str):
    match = re.search(rf"\b{re.escape(name)}\s*=\s*", html)
    if match is None:
        raise AssertionError(f"Missing JS constant: {name}")
    obj, _ = json.JSONDecoder().raw_decode(html, match.end())
    return obj


@unittest.skipUnless((ROOT / ".git").exists(), "Requires a repository checkout")
class DataAndSiteIntegrityTests(unittest.TestCase):
    def test_ibge_production_snapshot_and_missing_values(self):
        from scripts.check_production_history import check, normalize
        check(False)
        rows = [{"NC": "Nível"}, *[
            {"NC": "1", "D1C": "1", "D2C": "105", "D3C": str(y),
             "D4C": c, "MN": "Cabeças", "V": "0" if y == 1974 else "-"}
            for y in range(1974, 2026)
            for c in "2670 2675 2672 32794 32795 2681 2677 32796 32793 2680".split()]]
        self.assertEqual(normalize(rows, 3939, 1)["2670"]["1"][0][:2], [0, "-"])
        for bad in (rows[:-1], rows+[rows[1]], rows[:-1]+[dict(rows[-1], MN="Toneladas")],
                    rows[:-1]+[dict(rows[-1], V="NaN")], rows[:-1]+[dict(rows[-1], D1C="31")]):
            with self.assertRaises(ValueError):
                normalize(bad, 3939, 1)

    def test_standalone_pages_share_navigation_styles_and_season_models(self):
        from scripts.sync_interface import MENU, render

        pages = sorted(DOCS.glob("*.html"))
        expected = {"index"} | {k for group in MENU.values() for k in group if "#" not in k}
        self.assertEqual({p.stem for p in pages}, expected)
        for page in pages:
            with self.subTest(page=page.name):
                self.assertTrue(render(page) == page.read_text(encoding="utf-8"),
                                "Run python scripts/sync_interface.py --write")

    def test_market_archives_raw_sha256_and_observations(self):
        idx = json.loads((DOCS / "market-data" / "index.json").read_text(encoding="utf-8"))
        self.assertEqual(idx["schema"], "agrofinbr-cepea-archive-v1")
        self.assertEqual(len(idx["files"]), 31)

        total_series = 0
        total_obs = 0
        keys = Counter()
        for entry in idx["files"]:
            path = DOCS / entry["file"]
            raw = path.read_bytes()
            self.assertEqual(
                hashlib.sha256(raw).hexdigest(),
                entry["data_sha256"],
                f"Raw SHA-256 mismatch (check LF endings) in {entry['file']}",
            )
            payload = json.loads(raw.decode("utf-8"))
            self.assertEqual(payload[0], "agrofinbr-market-v1")
            rows = payload[1]
            self.assertEqual(len(rows), len(entry["series"]))
            for row, meta in zip(rows, entry["series"]):
                prod, mkt, unit, kind, freq, src, pts = row
                self.assertEqual([prod, mkt, unit, kind, freq, src], meta["key"])
                self.assertEqual(len(pts), meta["count"])
                self.assertGreater(len(pts), 0)
                dates = [d for d, _ in pts]
                self.assertEqual(dates, sorted(dates))
                self.assertEqual(len(dates), len(set(dates)))
                for d, price in pts:
                    date.fromisoformat(d)
                    val = Decimal(price)
                    self.assertTrue(val.is_finite() and val > 0)
                self.assertEqual(pts[0][0], meta["first"])
                self.assertEqual(pts[-1][0], meta["last"])
                self.assertEqual(pts[-1][1], meta["latest"])
                keys[(prod, mkt, unit, kind, freq, src)] += 1
                total_series += 1
                total_obs += len(pts)

        self.assertEqual(total_series, 191)
        self.assertEqual(total_obs, 271480)
        self.assertTrue(all(v == 1 for v in keys.values()))

    def test_mercado_embedded_coverage_and_consistency(self):
        html = (DOCS / "mercado.html").read_text(encoding="utf-8")
        catalog = _extract_js_json(html, "CATALOG")
        ipca = _extract_js_json(html, "PUBLIC_IPCA")
        slaughter = _extract_js_json(html, "SLAUGHTER")
        progress = _extract_js_json(html, "CROP_PROGRESS")

        self.assertEqual(len(catalog), 63)
        self.assertEqual(ipca[0], "agrofinbr-ipca-v1")
        self.assertEqual(len(ipca[1]), 389)
        self.assertEqual(ipca[1][0][0], "1994-07")
        self.assertEqual(ipca[1][-1], ["2026-11", "7734.33"])
        for i, (month, _) in enumerate(ipca[1]):
            year, offset = divmod(1994 * 12 + 6 + i, 12)
            self.assertEqual(month, f"{year}-{offset+1:02d}")
        payload = json.dumps(ipca, separators=(",", ":")).encode()
        self.assertEqual(hashlib.sha256(payload).hexdigest(),
                         "32cd364e83f248e671acbc2812513f7fd75c4067b1f2e648da2823211d911305")
        self.assertEqual(slaughter[0], "agrofinbr-slaughter-v1")
        self.assertEqual(len(slaughter[1]), 118)
        self.assertEqual(slaughter[1][0][0], "1997-Q1")
        self.assertEqual(slaughter[1][-1][0], "2026-Q2")
        self.assertEqual(len(progress), 5)

        all_series = []
        for name in ("SNAPSHOT", "SUPPLEMENTAL", "CEPEA_HISTORY"):
            block = _extract_js_json(html, name)
            self.assertEqual(block[0], "agrofinbr-market-v1")
            all_series.extend(block[1])

        idx = json.loads((DOCS / "market-data" / "index.json").read_text(encoding="utf-8"))
        for entry in idx["files"]:
            all_series.extend(json.loads((DOCS / entry["file"]).read_text(encoding="utf-8"))[1])

        self.assertEqual(len(all_series), 417)
        self.assertEqual(sum(len(row[6]) for row in all_series), 309212)
        unique_keys = Counter(tuple(row[:6]) for row in all_series)
        self.assertEqual(len(unique_keys), 417)
        covered_products = {row[0] for row in all_series}
        self.assertTrue(covered_products <= set(catalog))
        self.assertEqual(len(covered_products), 34)
        self.assertEqual(len(set(catalog) - covered_products), 29)
        self.assertIn("Apenas 1 observação disponível neste recorte", html)

    def test_all_18_pages_csp_hashes_links_and_presentation_guards(self):
        sys.path.insert(0, str(SCRIPTS))
        import build_market_offline as bmo
        import check_site_structure as css

        pages = {}
        html_files = sorted(DOCS.glob("*.html"))
        self.assertEqual(len(html_files), 18)
        for path in html_files:
            page = css.Page(path.name)
            page.feed(path.read_text(encoding="utf-8"))
            page.close()
            page.require(
                page.lang == "pt-BR" and page.h1 == 1 and page.titles == 1 and page.viewport,
                "missing language, title, primary heading or mobile viewport",
            )
            page.require(
                page.main_count == 1
                and page.skip_targets == ["-1"]
                and page.first_link == ("skip-main", "#conteudo-principal"),
                "missing primary landmark or keyboard skip link",
            )
            page.require(len(set(page.ids)) == len(page.ids), "duplicate static IDs")
            page.require(set(page.labels) <= set(page.ids), "label points to absent static control")
            page.require(
                len(page.policies) == 1 and page.current_script is None,
                "missing/duplicate CSP or unfinished script",
            )
            directives = [s.strip().split() for s in page.policies[0].split(";") if s.strip()]
            policy = {p[0]: p[1:] for p in directives}
            page.require(len(policy) == len(directives), "duplicate CSP directive")
            for key in ("default-src", "object-src", "base-uri", "form-action"):
                page.require(policy.get(key) == ["'none'"], f"unexpected {key} policy")
            page.require(
                policy.get("connect-src") == (["'self'"] if page.filename == "mercado.html" else ["'none'"]),
                "unexpected network policy",
            )
            hashes = [
                "'sha256-" + base64.b64encode(hashlib.sha256(s.encode("utf-8")).digest()).decode("ascii") + "'"
                for s in page.scripts
            ]
            page.require(
                sorted(policy.get("script-src", [])) == sorted(hashes)
                or (not hashes and policy.get("script-src") == ["'none'"]),
                "CSP script hashes differ from actual scripts",
            )
            pages[path.name] = page

        for page in pages.values():
            for href in page.links:
                u = urlsplit(href)
                if u.scheme in ("http", "https"):
                    self.assertTrue(bool(u.netloc))
                    continue
                self.assertTrue(not u.scheme and not u.netloc)
                dest = (DOCS / unquote(u.path or page.filename)).resolve()
                self.assertTrue(dest.is_relative_to(DOCS) and dest.is_file())
                if u.fragment and dest.suffix == ".html":
                    self.assertIn(unquote(u.fragment), pages[dest.name].ids)

        bmo.template_contract((DOCS / "mercado.html").read_text(encoding="utf-8"))

        # Check pre-DOM model sync and CSP hash for comparar.html (same contract as sync_study_browser.cjs).
        def core(filename: str) -> str:
            src = SCRIPT_RE.findall((DOCS / filename).read_text(encoding="utf-8"))[0]
            idx = src.index('if(typeof document!=="undefined")')
            return src[:idx]

        comp = (DOCS / "comparar.html").read_text(encoding="utf-8")
        synced = re.sub(
            r"(// BEGIN CASH MODEL\nconst cashModel=\(\(\)=>\{\n)[\s\S]*?(\nreturn \{analyze,formatMicro,cents,validStart,validCode\};\n\}\)\(\);\n// END CASH MODEL)",
            lambda m: m.group(1) + core("projeto.html") + m.group(2),
            comp,
        )
        synced = re.sub(
            r"(// BEGIN MODULE MODEL\nconst moduleModel=\(\(\)=>\{\n)[\s\S]*?(\nreturn \{portfolio,succession\};\n\}\)\(\);\n// END MODULE MODEL)",
            lambda m: m.group(1) + core("continuidade.html") + m.group(2),
            synced,
        )
        self.assertEqual(synced, comp)

        # Presentation guards: omit undefined cards and keep minus before R$.
        self.assertIn('if(value===null||value===undefined||value==="—")continue', (DOCS / "safra.html").read_text(encoding="utf-8"))
        self.assertIn("if(value===null)continue", (DOCS / "pecuaria.html").read_text(encoding="utf-8"))
        self.assertIn('if(value===null||value===undefined||value==="—")continue', (DOCS / "decisoes.html").read_text(encoding="utf-8"))
        self.assertIn('?"-R$ ":"R$ ")', comp)
        self.assertIn('(x<0?"−R$ ":"R$ ")', (DOCS / "continuidade.html").read_text(encoding="utf-8"))

        # Site-wide structure, metadata, responsive grid, focus contrast, scroll accessibility, and thead scope guards.
        self.assertIn(
            ".quick{margin:18px 0;display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,210px),1fr));gap:12px}",
            (DOCS / "painel.html").read_text(encoding="utf-8"),
        )
        for path in html_files:
            raw = path.read_text(encoding="utf-8")
            non_script = SCRIPT_RE.sub("", raw)
            lower = non_script.lower()
            self.assertIn('name="description"', lower, f"{path.name} missing meta description")
            self.assertIsNotNone(re.search(r"<noscript\b", lower), f"{path.name} missing <noscript>")
            self.assertIsNotNone(re.search(r"<footer\b", lower), f"{path.name} missing <footer>")

            for bad_focus in ("#8eaf98", "#8cae96", "#90b49d", "#91b7a1"):
                self.assertNotIn(bad_focus, non_script, f"{path.name} still uses low-contrast focus {bad_focus}")

            nav_match = re.search(r"<nav\b[^>]*>([\s\S]*?)</nav>", non_script)
            self.assertIsNotNone(nav_match, f"{path.name} missing <nav>")
            nav_stray = re.sub(r"<a\b[^>]*>[\s\S]*?</a>", "", nav_match.group(1)).strip()
            self.assertEqual(nav_stray, "", f"{path.name} has stray text in <nav>: {nav_stray!r}")

            for scroll_tag in re.findall(r'<div\b[^>]*\bclass="scroll"[^>]*>', non_script):
                self.assertIn('tabindex="0"', scroll_tag, f"{path.name} scroll container missing tabindex='0'")
                self.assertIn('role="region"', scroll_tag, f"{path.name} scroll container missing role='region'")
                self.assertIn("aria-label=", scroll_tag, f"{path.name} scroll container missing aria-label")
                self.assertIn(".scroll:focus-visible", non_script, f"{path.name} missing .scroll:focus-visible CSS")

            for thead in re.findall(r"<thead>[\s\S]*?</thead>", non_script):
                for th in re.findall(r"<th\b[^>]*>", thead):
                    self.assertIn("scope=", th, f"{path.name} <th> inside <thead> missing scope attribute")

            for field_name, digits in re.findall(r"(minimumFractionDigits|maximumFractionDigits)\s*:\s*(\d+)", raw):
                self.assertLessEqual(int(digits), 2, f"{path.name} display {field_name}={digits} exceeds 2 decimals")

    def test_all_18_pages_accessibility_structure(self) -> None:
        from html.parser import HTMLParser

        class A11yAudit(HTMLParser):
            def __init__(self) -> None:
                super().__init__()
                self.headings: list[int] = []
                self.btns_no_type = 0
                self.ids: list[str] = []
                self.imgs_no_alt = 0
                self.navs_no_label = 0
                self.svgs_no_a11y = 0
                self.in_script = False

            def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
                if tag == "script":
                    self.in_script = True
                    return
                if self.in_script:
                    return
                d = dict(attrs)
                if tag in ("h1", "h2", "h3", "h4", "h5", "h6"):
                    self.headings.append(int(tag[1]))
                if "id" in d and d["id"] is not None:
                    self.ids.append(d["id"])
                if tag == "button" and "type" not in d:
                    self.btns_no_type += 1
                if tag == "img" and "alt" not in d:
                    self.imgs_no_alt += 1
                if tag == "nav" and "aria-label" not in d and "aria-labelledby" not in d:
                    self.navs_no_label += 1
                if tag == "svg" and d.get("aria-hidden") != "true" and "aria-label" not in d and "aria-labelledby" not in d:
                    self.svgs_no_a11y += 1

            def handle_endtag(self, tag: str) -> None:
                if tag == "script":
                    self.in_script = False

        html_files = sorted(DOCS.glob("*.html"))
        self.assertEqual(len(html_files), 18)
        for path in html_files:
            audit = A11yAudit()
            audit.feed(path.read_text(encoding="utf-8"))
            skips = [(audit.headings[i], audit.headings[i + 1]) for i in range(len(audit.headings) - 1) if audit.headings[i + 1] > audit.headings[i] + 1]
            dups = sorted({x for x in audit.ids if audit.ids.count(x) > 1})
            self.assertEqual(skips, [], f"{path.name} skipped heading levels: {skips}")
            self.assertEqual(dups, [], f"{path.name} duplicate DOM IDs: {dups}")
            self.assertEqual(audit.btns_no_type, 0, f"{path.name} has <button> without explicit type")
            self.assertEqual(audit.imgs_no_alt, 0, f"{path.name} has <img> without alt")
            self.assertEqual(audit.navs_no_label, 0, f"{path.name} has <nav> without aria-label/labelledby")
            self.assertEqual(audit.svgs_no_a11y, 0, f"{path.name} has <svg> without aria-hidden/label")
