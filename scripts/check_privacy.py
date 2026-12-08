"""Small, dependency-free release guard; does not replace full secret scanning.

Inspect tracked source and distribution members in memory. Never print matching
values. Do not inspect unrelated directories, user files or environment secrets.
"""
import argparse
from pathlib import Path, PurePosixPath
import re
import subprocess
import sys
import tarfile
import zipfile

MAX_MEMBER = 5_000_000
MAX_TOTAL = 25_000_000
MAX_FILES = 1000
PATTERNS = (
    ("credential-shaped value", re.compile(
        r"\b(?:gh[pousr]_[A-Za-z0-9]{20,}|github_pat_[A-Za-z0-9_]{20,}|"
        r"pypi-[A-Za-z0-9_-]{20,}|sk-(?:proj-)?[A-Za-z0-9_-]{20,}|"
        r"AKIA[A-Z0-9]{16}|xox[baprs]-[A-Za-z0-9-]{10,})\b")),
    ("private key marker", re.compile(r"-----BEGIN (?:[A-Z]+ )?PRIVATE KEY-----")),
    ("personal identifier shape", re.compile(r"\b\d{3}\.\d{3}\.\d{3}-\d{2}\b")),
    ("personal machine path", re.compile(r"(?:^|[\s\"'=(])(?:[A-Za-z]:\\Users\\|/(?:home|Users)/[A-Za-z0-9._-]+/)", re.MULTILINE)),
)
SENSITIVE_NAMES = {".env", ".pypirc", "credentials.json", "secrets.json"}
SENSITIVE_SUFFIXES = {".pem", ".key", ".p12", ".pfx", ".kdbx", ".csv", ".xlsx", ".xls", ".pdf"}
ROOT_DOCS = {"LICENSE", "README.md", "README.en.md", "CHANGELOG.md",
             "CONTRIBUTING.md", "SECURITY.md", "PRIVACY.md", "MANIFEST.in", "pyproject.toml"}
METADATA = {"PKG-INFO", "SOURCES.txt", "dependency_links.txt", "entry_points.txt",
            "requires.txt", "top_level.txt", "not-zip-safe"}
WHEEL_METADATA = {"METADATA", "WHEEL", "RECORD", "entry_points.txt", "top_level.txt",
                  "licenses/LICENSE", "LICENSE"}


def findings(text):
    """Return categories only, not the potentially sensitive matching strings."""
    return [label for label, pattern in PATTERNS if pattern.search(text)]


def safe_name(name):
    if not name or "\\" in name or "\x00" in name or any(ord(c) < 32 for c in name):
        raise ValueError("Unsafe archive member name.")
    p = PurePosixPath(name)
    if p.is_absolute() or ".." in p.parts or "." in p.parts or ":" in name:
        raise ValueError("Unsafe archive member name.")
    if p.name in SENSITIVE_NAMES or p.name.startswith(".env.") or p.suffix.lower() in SENSITIVE_SUFFIXES:
        raise ValueError("Potential private file in tracked source or distribution.")
    return p


def inspect_text(data):
    if len(data) > MAX_MEMBER:
        raise ValueError("Member exceeds inspection size limit.")
    try:
        body = data.decode("utf-8")
    except UnicodeDecodeError:
        raise ValueError("Unexpected non-text member.") from None
    hits = findings(body)
    if hits:
        raise ValueError("Potential sensitive content: " + ", ".join(hits))


def tracked_files(root):
    raw = subprocess.run(["git", "ls-files", "-z"], cwd=root, check=True,
                         capture_output=True).stdout
    return {x.decode("utf-8") for x in raw.split(b"\0") if x}


def scan_source(root, tracked):
    for name in sorted(tracked):
        p = safe_name(name)
        if not p.parts:
            raise ValueError("Invalid tracked path.")
        path = root / name
        if path.is_symlink() or not path.is_file():
            raise ValueError("Unexpected tracked symlink or missing file.")
        try:
            if path.stat().st_size > MAX_MEMBER:
                raise ValueError("Member exceeds inspection size limit.")
            inspect_text(path.read_bytes())
        except ValueError as exc:
            # Do not print raw content or untrusted path text.
            raise ValueError(f"Tracked source check failed: {exc}") from None


def approved_member(name, kind, tracked):
    p = safe_name(name)
    parts = p.parts
    if kind == "wheel":
        if parts[0] == "agrofinbr" and len(parts) >= 2:
            return p.suffix == ".py" and ("src/" + str(p)) in tracked
        if re.fullmatch(r"agrofinbr-[0-9][A-Za-z0-9_.]*\.dist-info", parts[0]):
            return "/".join(parts[1:]) in WHEEL_METADATA
        return False
    if len(parts) < 2 or not re.fullmatch(r"agrofinbr-[0-9][A-Za-z0-9_.-]*", parts[0]):
        return False
    rel = "/".join(parts[1:])
    if rel in ("PKG-INFO", "setup.cfg"):
        return True
    if re.fullmatch(r"src/agrofinbr\.egg-info/[^/]+", rel):
        return parts[-1] in METADATA
    if rel not in tracked:
        return False
    if rel in ROOT_DOCS:
        return True
    if rel.startswith("src/agrofinbr/"):
        return p.suffix == ".py"
    if rel.startswith("docs/"):
        return p.suffix == ".md"
    if rel.startswith(("tests/", "examples/", "scripts/")):
        return p.suffix == ".py"
    return False


def scan_archive(path, tracked):
    if path.stat().st_size > MAX_TOTAL:
        raise ValueError("Archive exceeds inspection size limit.")
    seen = set()
    total = 0

    def check(name, size, read, kind):
        nonlocal total
        if name in seen:
            raise ValueError("Duplicate archive member.")
        seen.add(name)
        if len(seen) > MAX_FILES or size < 0 or size > MAX_MEMBER:
            raise ValueError("Archive member limit exceeded.")
        total += size
        if total > MAX_TOTAL:
            raise ValueError("Archive expanded size limit exceeded.")
        if not approved_member(name, kind, tracked):
            raise ValueError("Unexpected archive member outside the tracked release allowlist.")
        data = read()
        if len(data) != size:
            raise ValueError("Archive member size mismatch.")
        inspect_text(data)

    if path.name.endswith(".whl"):
        with zipfile.ZipFile(path) as archive:
            for info in archive.infolist():
                safe_name(info.filename)
                if info.is_dir():
                    continue
                if (info.external_attr >> 16) & 0o170000 == 0o120000:
                    raise ValueError("Archive contains a symbolic link.")
                check(info.filename, info.file_size, lambda: archive.read(info), "wheel")
    elif path.name.endswith(".tar.gz"):
        with tarfile.open(path, "r:gz") as archive:
            for member in archive:
                safe_name(member.name)
                if member.isdir():
                    continue
                if not member.isfile():
                    raise ValueError("Archive contains a non-regular file.")
                def read_member():
                    with archive.extractfile(member) as stream:
                        return stream.read(MAX_MEMBER + 1)
                check(member.name, member.size, read_member, "sdist")
    else:
        raise ValueError("Unexpected distribution file type.")
    if not seen:
        raise ValueError("Distribution is empty.")
    return len(seen)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dist", type=Path, help="Inspect wheel and source distribution")
    args = parser.parse_args(argv)
    root = Path(__file__).resolve().parent.parent
    try:
        tracked = tracked_files(root)
        scan_source(root, tracked)
        print(f"Privacy guard: {len(tracked)} tracked text files checked.")
        if args.dist is not None:
            archives = sorted(p for p in args.dist.iterdir() if p.is_file())
            if (len(archives) != 2 or sum(p.name.endswith(".whl") for p in archives) != 1
                    or sum(p.name.endswith(".tar.gz") for p in archives) != 1):
                raise ValueError("Expected exactly one wheel and one source distribution.")
            count = sum(scan_archive(p, tracked) for p in archives)
            print(f"Distribution guard: 2 archives, {count} members checked; no findings.")
    except (ValueError, OSError, subprocess.CalledProcessError, zipfile.BadZipFile, tarfile.TarError) as exc:
        # Error details from files and subprocesses may themselves be sensitive.
        message = str(exc) if isinstance(exc, ValueError) else "Unable to inspect release inputs."
        print("Privacy guard failed: " + message, file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
