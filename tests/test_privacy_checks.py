import importlib.util
import io
from pathlib import Path
import tarfile
import tempfile
import unittest
import zipfile

path = Path(__file__).resolve().parents[1] / "scripts" / "check_privacy.py"
spec = importlib.util.spec_from_file_location("check_privacy", path)
guard = importlib.util.module_from_spec(spec)
spec.loader.exec_module(guard)


class PrivacyGuardTests(unittest.TestCase):
    def test_patterns_report_categories_only(self):
        fake = "gh" + "p_" + "A" * 24
        self.assertEqual(guard.findings(fake), ["credential-shaped value"])
        self.assertNotIn(fake, str(guard.findings(fake)))
        self.assertEqual(guard.findings("Public sample with no secrets."), [])

    def test_path_and_allowlist(self):
        tracked = {"src/agrofinbr/finance.py", "README.md", "docs/credit.md"}
        self.assertTrue(guard.approved_member("agrofinbr/finance.py", "wheel", tracked))
        self.assertTrue(guard.approved_member("agrofinbr-0.5.1/docs/credit.md", "sdist", tracked))
        self.assertFalse(guard.approved_member("agrofinbr-0.5.1/notes.txt", "sdist", tracked))
        self.assertFalse(guard.approved_member("agrofinbr/untracked.py", "wheel", tracked))
        for name in ("../outside.txt", "/absolute.txt", "local/.env", "report.xlsx", "folder/a.pem"):
            with self.subTest(name=name), self.assertRaises(ValueError):
                guard.safe_name(name)

    def test_wheel_accepts_tracked_and_rejects_extra(self):
        tracked = {"src/agrofinbr/finance.py"}
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp) / "example.whl"
            with zipfile.ZipFile(p, "w") as archive:
                archive.writestr("agrofinbr/finance.py", "x = 1\n")
                archive.writestr("agrofinbr-0.5.1.dist-info/METADATA", "Name: agrofinbr\n")
            self.assertEqual(guard.scan_archive(p, tracked), 2)
            with zipfile.ZipFile(p, "a") as archive:
                archive.writestr("agrofinbr/untracked.py", "x = 2")
            with self.assertRaisesRegex(ValueError, "allowlist"):
                guard.scan_archive(p, tracked)

    def test_tar_rejects_links(self):
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp) / "example.tar.gz"
            with tarfile.open(p, "w:gz") as archive:
                data = b"Public readme"
                item = tarfile.TarInfo("agrofinbr-0.5.1/README.md")
                item.size = len(data)
                archive.addfile(item, io.BytesIO(data))
                link = tarfile.TarInfo("agrofinbr-0.5.1/extra")
                link.type = tarfile.SYMTYPE
                link.linkname = "README.md"
                archive.addfile(link)
            with self.assertRaisesRegex(ValueError, "non-regular"):
                guard.scan_archive(p, {"README.md"})

    def test_synthetic_sensitive_content_is_blocked(self):
        marker = "-----BEGIN " + "PRIVATE KEY-----"
        with self.assertRaisesRegex(ValueError, "private key marker"):
            guard.inspect_text(marker.encode())


    def test_public_url_does_not_match_local_home_path(self):
        public_url = "https://example.org/home/public-article/"
        local_path = "/" + "home/" + "fictional-user/" + "private.txt"
        windows_path = "C:" + "\\" + "Users" + "\\" + "fictional-user" + "\\" + "notes.txt"
        self.assertEqual(guard.findings(public_url), [])
        self.assertIn("personal machine path", guard.findings("Location: " + local_path))
        self.assertIn("personal machine path", guard.findings(windows_path))
