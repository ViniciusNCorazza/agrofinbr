"""Verify the portable evaluation as shipped, including links and example boundaries."""
from hashlib import sha256
import json
from pathlib import Path
import posixpath
import re
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch
from urllib.parse import urlsplit
from zipfile import ZIP_DEFLATED, ZipFile

from scripts import build_evaluation, sync_interface


class EvaluationTests(unittest.TestCase):
    def test_archive_and_direct_examples(self):
        with TemporaryDirectory() as folder:
            output = Path(folder) / "evaluation.zip"
            digest = build_evaluation.build(output)
            self.assertEqual(digest, sha256(output.read_bytes()).hexdigest())
            self.assertEqual(build_evaluation.verify(output), digest)
            with ZipFile(output) as package:
                self.assertIsNone(package.testzip())
                for info in package.infolist():
                    self.assertEqual(info.date_time, (1980, 1, 1, 0, 0, 0))
                    self.assertEqual(info.create_system, 3)
                    self.assertEqual(info.external_attr >> 16, 0o100644)
                    self.assertEqual(info.compress_type, ZIP_DEFLATED)
                names = set(package.namelist())
                self.assertEqual(len(names), len(package.namelist()))
                self.assertEqual(len([n for n in names if n.endswith(".html")]), 19)
                self.assertFalse(any(n.endswith((".py", ".xls", ".xlsx")) for n in names))
                for name in ["LICENSE", "PRIVACY.md", "SECURITY.md", "docs/projeto.html"]:
                    self.assertEqual(package.read(name), (build_evaluation.ROOT / name).read_bytes())
                start = package.read("ABRIR.html").decode()
                self.assertIn('href="docs/painel.html#pam-soja-41-2025"', start)
                self.assertIn('href="docs/painel.html#ppm-leite-31-2025"', start)
                self.assertIn('href="docs/painel.html#credito-br"', start)
                self.assertIn(b'id="bc-report"', package.read("docs/painel.html"))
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

    def test_verification_rejects_changes_without_overwriting_or_opening_a_zip(self):
        with TemporaryDirectory() as folder, patch.object(build_evaluation, "archive_bytes", return_value=b"1234"):
            path = Path(folder) / "evaluation.zip"
            with self.assertRaises(FileNotFoundError):
                build_evaluation.verify(path)
            for data in (b"", b"123", b"1334", b"12345", b"PK\x03\x04"):
                with self.subTest(data=data):
                    path.write_bytes(data)
                    with self.assertRaisesRegex(ValueError, "differs"):
                        build_evaluation.verify(path)
                    with self.assertRaises(FileExistsError):
                        build_evaluation.build(path)
                    self.assertEqual(path.read_bytes(), data)

    def test_reject_own_data_reports_and_markup(self):
        for data in (["v1", "own", [], [], [], []], ["v1", "demo", [{"audit": {}}], [], [], []],
                     ["v1", "demo", ["</script>"], [], [], []]):
            with self.subTest(data=data), patch.object(Path, "read_text", return_value=json.dumps(data)):
                with self.assertRaises(ValueError):
                    sync_interface.guide_examples()
