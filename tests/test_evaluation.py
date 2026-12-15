"""Verify the portable evaluation as shipped, including links and example boundaries."""
import json
from pathlib import Path
import posixpath
import re
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch
from urllib.parse import urlsplit
from zipfile import ZipFile

from scripts import build_evaluation, sync_interface


class EvaluationTests(unittest.TestCase):
    def test_archive_and_direct_examples(self):
        with TemporaryDirectory() as folder:
            output = Path(folder) / "evaluation.zip"
            build_evaluation.build(output)
            with ZipFile(output) as package:
                self.assertIsNone(package.testzip())
                names = set(package.namelist())
                self.assertEqual(len(names), len(package.namelist()))
                self.assertEqual(len([n for n in names if n.endswith(".html")]), 19)
                self.assertFalse(any(n.endswith((".py", ".xls", ".xlsx")) for n in names))
                for name in ["LICENSE", "PRIVACY.md", "SECURITY.md", "docs/projeto.html"]:
                    self.assertEqual(package.read(name), (build_evaluation.ROOT / name).read_bytes())
                start = package.read("ABRIR.html").decode()
                links = re.findall(r'href="docs/projeto.html#exemplo-([^"]+)"', start)
                self.assertCountEqual(links, sync_interface.EXAMPLES)
                self.assertEqual({n for n in names if n.startswith("exemplos/")},
                                 {f"exemplos/{key}.json" for key in links})
                source = package.read("docs/projeto.html").decode()
                examples = json.loads(re.search(r"const guideExamples=(.*);", source)[1])
                for key in links:
                    self.assertEqual(examples[key], json.loads(package.read(f"exemplos/{key}.json")))
                for name in sorted(names):
                    if name.endswith(".md"):
                        pattern = r"\]\(([^)\s]+)\)"
                    elif name.endswith(".html"):
                        pattern = r'href="([^"]+)"'
                    else:
                        continue
                    for href in re.findall(pattern, package.read(name).decode()):
                        url = urlsplit(href)
                        if not url.scheme and not url.netloc and url.path:
                            dest = posixpath.normpath(posixpath.join(posixpath.dirname(name), url.path))
                            self.assertIn(dest, names, (name, href))

    def test_reject_own_data_reports_and_markup(self):
        for data in (["v1", "own", [], [], [], []], ["v1", "demo", [{"audit": {}}], [], [], []],
                     ["v1", "demo", ["</script>"], [], [], []]):
            with self.subTest(data=data), patch.object(Path, "read_text", return_value=json.dumps(data)):
                with self.assertRaises(ValueError):
                    sync_interface.guide_examples()
