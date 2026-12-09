"""Repository-only guard for the permanent continuity documentation."""
from pathlib import Path
import re
import unittest
from urllib.parse import unquote, urlsplit

ROOT = Path(__file__).resolve().parents[1]
DOCS = (
    "AGENTS.md", "PROJECT_STATE.md", "ROADMAP.md", "CHANGELOG.md",
    "HANDOFF.md", "TESTS.md", "DATA_SOURCES.md",
)
LINK = re.compile(r"(?<!!)\[[^\]\n]+\]\(([^)\s]+)\)")


@unittest.skipUnless((ROOT / ".git").exists(), "Requires a repository checkout")
class ContinuityDocsTests(unittest.TestCase):
    def test_required_documents(self):
        for name in DOCS:
            with self.subTest(name=name):
                path = ROOT / name
                self.assertTrue(path.is_file() and not path.is_symlink())
                self.assertTrue(path.read_text(encoding="utf-8").strip())

    def test_relative_file_links(self):
        for name in DOCS:
            path = ROOT / name
            for target in LINK.findall(path.read_text(encoding="utf-8")):
                parts = urlsplit(target)
                if parts.scheme or parts.netloc or not parts.path:
                    continue
                with self.subTest(document=name, target=target):
                    destination = (path.parent / unquote(parts.path)).resolve()
                    self.assertTrue(destination.is_relative_to(ROOT))
                    self.assertTrue(destination.exists(), f"Missing local link: {target}")

    def test_readme_entry_point(self):
        readme = (ROOT / "README.md").read_text(encoding="utf-8")
        for name in ("AGENTS.md", "HANDOFF.md", "PROJECT_STATE.md", "ROADMAP.md"):
            with self.subTest(name=name):
                self.assertIn(f"]({name})", readme)
