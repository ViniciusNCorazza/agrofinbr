"""Package the reviewed static site and synthetic examples, without a server."""
import argparse
import base64
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
import posixpath
import re
from urllib.parse import urlsplit
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

if __package__:
    from .build_market_offline import ROOT, script_hash, template_contract
    from .sync_interface import EXAMPLES, guide_examples
else:
    from build_market_offline import ROOT, script_hash, template_contract
    from sync_interface import EXAMPLES, guide_examples

DOCS = ROOT / "docs"
PAGES = ("atividades comparar continuidade custos decisoes hedge index investimentos liquidez "
         "maquinas mercado painel pecuaria planejamento projeto propriedade risco safra").split()
DOCUMENTS = ("LICENSE", "DATA_SOURCES.md", "PRIVACY.md", "SECURITY.md", "docs/usability.md",
             "docs/market.md", "docs/regional.md", "docs/credit.md", "docs/project.md", "docs/livestock.md")


def offline_document(name, included):
    """Keep local links usable and identify repository-only references without bundling source code."""
    original = (ROOT / name).read_bytes()
    if not name.endswith(".md"):
        return original

    def reference(match):
        label, href = match.groups()
        url = urlsplit(href)
        if url.scheme or url.netloc or not url.path:
            return match[0]
        target = posixpath.normpath(posixpath.join(posixpath.dirname(name), url.path))
        if target in included:
            return match[0]
        if target.startswith("../") or target.startswith("/") or not (ROOT / target).is_file():
            raise ValueError(f"Unknown document link in {name}: {href}")
        return f"{label} (no repositório, `{target}`)"

    return re.sub(r"\[([^\]]+)\]\(([^)\s]+)\)", reference, original.decode()).encode()


def market_bundle():
    template = (DOCS / "mercado.html").read_text(encoding="utf-8")
    scripts, hashes, _, _ = template_contract(template)
    marker = "const PACKAGED_ARCHIVES=null;"
    index = (DOCS / "market-data/index.json").read_bytes()
    entries = json.loads(index)["files"]
    embedded = json.JSONDecoder().raw_decode(scripts[0].split("const ARCHIVE_FILES=")[1])[0]
    if entries != embedded or scripts[0].count(marker) != 1:
        raise ValueError("Unexpected archive manifest or script.")
    raw = {}
    for entry in entries:
        path = entry["file"]
        if not re.fullmatch(r"market-data/cepea-[a-z0-9-]+\.json", path) or path in raw:
            raise ValueError("Invalid archive name.")
        data = (DOCS / path).read_bytes()
        if sha256(data).hexdigest() != entry["data_sha256"]:
            raise ValueError("Archive changed.")
        raw[path] = data
    packed = {k: base64.b64encode(v).decode("ascii") for k, v in raw.items()}
    model = scripts[0].replace(marker, "const PACKAGED_ARCHIVES=" + json.dumps(packed) + ";")
    html = template.replace(scripts[0], model).replace(hashes[0], script_hash(model))
    raw["market-data/index.json"] = index
    return html.replace("connect-src 'self'", "connect-src 'none'"), raw


def _member(bundle, name, data):
    # A checkout's mtime, permissions and time zone do not identify the reviewed edition.
    info = ZipInfo(name, date_time=(1980, 1, 1, 0, 0, 0))
    info.create_system = 3
    info.external_attr = 0o100644 << 16
    bundle.writestr(info, data, compress_type=ZIP_DEFLATED, compresslevel=9)


def archive_bytes():
    """Render the allowlisted package with stable order and ZIP metadata."""
    assets = ROOT / "scripts" / "evaluation"
    start = (assets / "ABRIR.html").read_text(encoding="utf-8")
    links = re.findall(r'href="docs/projeto.html#exemplo-([^"]+)"', start)
    if sorted(links) != sorted(EXAMPLES) or (DOCS / "projeto.html").read_text(encoding="utf-8").count(guide_examples()) != 1:
        raise ValueError("Check example links and run python scripts/sync_interface.py --write.")
    html, files = market_bundle()
    included = {*DOCUMENTS, "ABRIR.html", *("docs/" + page + ".html" for page in PAGES),
                *("docs/" + key for key in files), *("exemplos/" + name + ".json" for name in EXAMPLES)}
    documents = {name: offline_document(name, included) for name in DOCUMENTS}
    output = BytesIO()
    with ZipFile(output, "w") as bundle:
        for name, data in documents.items():
            _member(bundle, name, data)
        for page in PAGES:
            name = "docs/" + page + ".html"
            _member(bundle, name, html.encode() if page == "mercado" else (ROOT / name).read_bytes())
        for path, data in files.items():
            _member(bundle, "docs/" + path, data)
        _member(bundle, "ABRIR.html", (assets / "ABRIR.html").read_bytes())
        for name in EXAMPLES:
            _member(bundle, "exemplos/" + name + ".json", (assets / (name + ".json")).read_bytes())
    return output.getvalue()


def build(output):
    data = archive_bytes()
    with open(output, "xb") as target:
        target.write(data)
    return sha256(data).hexdigest()


def verify(output):
    """Compare against the current tree without parsing or extracting the supplied archive."""
    expected = archive_bytes()
    with open(output, "rb") as supplied:
        if supplied.read(len(expected) + 1) != expected:
            raise ValueError("ZIP differs from this build. Check the source files and Python/zlib versions.")
    return sha256(expected).hexdigest()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    parser.add_argument("--verify", action="store_true", help="Compare an existing ZIP to a fresh build in memory.")
    args = parser.parse_args()
    try:
        digest = verify(args.output) if args.verify else build(args.output)
    except (OSError, ValueError) as error:
        parser.error(str(error))
    print(f"{'Verified' if args.verify else 'Created'} ZIP (SHA-256) {digest}")
