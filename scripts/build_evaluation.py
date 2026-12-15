"""Package the reviewed static site and synthetic examples, without a server."""
import argparse
import base64
from hashlib import sha256
import json
from pathlib import Path
import re
from zipfile import ZIP_DEFLATED, ZipFile

from build_market_offline import ROOT, script_hash, template_contract

DOCS = ROOT / "docs"
PAGES = ("atividades comparar continuidade custos decisoes hedge index investimentos liquidez "
         "maquinas mercado painel pecuaria planejamento projeto propriedade risco safra").split()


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


def build(output):
    html, files = market_bundle()
    assets = ROOT / "scripts" / "evaluation"
    with ZipFile(output, "x", compression=ZIP_DEFLATED, compresslevel=9) as bundle:
        for name in ("LICENSE", "DATA_SOURCES.md", "PRIVACY.md", "docs/usability.md", "docs/market.md",
                     "docs/regional.md", "docs/credit.md", "docs/project.md", "docs/livestock.md"):
            bundle.write(ROOT / name, name)
        for page in PAGES:
            name = "docs/" + page + ".html"
            if page == "mercado":
                bundle.writestr(name, html)
            else:
                bundle.write(ROOT / name, name)
        for path, data in files.items():
            bundle.writestr("docs/" + path, data)
        bundle.write(assets / "ABRIR.html", "ABRIR.html")
        for name in ("integrado", "soja-pr", "laranja-pr", "fazenda", "arroz", "revenda", "estoque"):
            bundle.write(assets / (name + ".json"), "exemplos/" + name + ".json")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    build(parser.parse_args().output)
