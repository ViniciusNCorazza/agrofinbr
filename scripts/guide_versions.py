"""Version the public observations accepted by the offline farm guide.

Run against the previous reviewed HTML after updating the current data.
Store reverse changes only. A null in a reverse change removes an addition.
Every edition, including those with unavailable points, must reconstruct.
"""
import argparse
from base64 import b64encode
from datetime import date
from hashlib import sha256
import json
from pathlib import Path
import re

if __package__:
    from .guide_crops import KG_CROPS
else:
    from guide_crops import KG_CROPS


def embedded(html, key):
    start = re.search(r"^ *const " + key + "=", html, re.M).end()
    return json.JSONDecoder().raw_decode(html, start)[0]


def observations(html):
    values = {}

    def put(product, source, region, day, cents):
        key = "|".join((product, source, region, day))
        if key in values or cents < 0:
            raise ValueError(f"Review duplicate or negative value for {key}")
        values[key] = f"{cents // 100}.{cents % 100:02}"

    for product, states in embedded(html, "WEEKLY").items():
        for uf, points in states.items():
            for day, price in points.items():
                if not re.fullmatch(r"\d+\.\d{2}", price):
                    raise ValueError("Expected two decimal places")
                put(product, "conab_siagro", uf, day, int(price.replace(".", "")))
    weeks, products = embedded(html, "PANEL")
    for product, states in products.items():
        for uf, vector in states.items():
            for day, v in zip(weeks, vector.split(","), strict=True):
                if v:
                    put(product, "conab_painel", uf, day, int(v))
    for product, places in embedded(html, "YIELDS").items():
        kg = {"arroz": 50, "mandioca": 1000, "cana": 1000, "laranja": 1000}.get(
            product, 1 if product in KG_CROPS else 60)
        for region, vectors in places.items():
            area, tonnes = (s.split(",") for s in vectors)
            for i, (a, t) in enumerate(zip(area, tonnes, strict=True), 2026 - len(area)):
                if a.isdigit() and t.isdigit() and int(a) and int(t):
                    divisor = int(a) * kg
                    put(product, "pam", region, str(i), (int(t) * 100000 + divisor // 2) // divisor)
    return values


def fingerprint(values):
    return sha256(json.dumps(values, sort_keys=True, separators=(",", ":")).encode()).hexdigest()


# Initial data snapshot of the guided plan (936f475). Never truncate old editions.
FIRST = ("2026-12-14", "ddb814c131c2263fbece7369fc7834ab98671746df670d588c5eb0c97c5a998f")


def verify(html):
    version, expected, history = embedded(html, "EDITIONS")
    data = observations(html)
    if fingerprint(data) != expected:
        raise ValueError("Unversioned price or yield change. Review the delta against the previous HTML.")
    for prior, digest, delta, *groups in history:
        if date.fromisoformat(prior) >= date.fromisoformat(version):
            raise ValueError("Unordered editions")
        if groups:
            # A whole new PAM category can be rolled back without indexing
            # thousands of individual nulls. The previous digest still must match.
            (products,) = groups
            known = {key.split("|")[0] for key in data if "|pam|" in key}
            if not products or len(set(products)) != len(products) or not set(products) <= known:
                raise ValueError("Invalid new PAM categories")
            prefixes = tuple(product + "|pam|" for product in products)
            if any(key.startswith(prefixes) for key in delta):
                raise ValueError("Overlapping PAM changes")
            data = {k: v for k, v in data.items() if not k.startswith(prefixes)}
        for key, value in delta.items():
            if value is None:
                del data[key]
            else:
                data[key] = value
        if fingerprint(data) != digest:
            raise ValueError(f"Historical data mismatch for {prior}")
        version, expected = prior, digest
    if (version, expected) != FIRST:
        raise ValueError("Missing original guide edition")


def advance(previous, updated, edition):
    verify(previous)
    old = embedded(previous, "EDITIONS")
    if old != embedded(updated, "EDITIONS"):
        raise ValueError("Use the direct predecessor, retaining the current version history")
    before, after = observations(previous), observations(updated)
    delta = {k: before.get(k) for k in sorted(before.keys() | after.keys()) if before.get(k) != after.get(k)}
    if not delta:
        raise ValueError("No change in guide observations")
    previous_pam = {key.split("|")[0] for key in before if "|pam|" in key}
    added = sorted({key.split("|")[0] for key in after if "|pam|" in key} - previous_pam)
    prior = [old[0], old[1], delta]
    if added:
        prefixes = tuple(code + "|pam|" for code in added)
        prior[2] = {k: v for k, v in delta.items() if not k.startswith(prefixes)}
        prior.append(added)
    entries = [edition, fingerprint(after), [prior, *old[2]]]
    doc = re.sub(r"^ const EDITIONS=.*?;$", " const EDITIONS=" +
                 json.dumps(entries, separators=(",", ":")) + ";", updated, flags=re.M)
    verify(doc)

    def script_hash(text):
        body = re.search(r"<script>(.*?)</script>", text, re.S).group(1)
        return "sha256-" + b64encode(sha256(body.encode()).digest()).decode()

    digest = script_hash(updated)
    if updated.count(digest) != 1:
        raise ValueError("Check current script and CSP first")
    return doc.replace(digest, script_hash(doc)), delta


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("previous", type=Path)
    parser.add_argument("edition", help="Next date in YYYY-MM-DD format")
    parser.add_argument("--write", action="store_true", help="Apply reviewed changes")
    args = parser.parse_args()
    path = Path(__file__).resolve().parents[1] / "docs/projeto.html"
    html, changes = advance(args.previous.read_text(encoding="utf-8"), path.read_text(encoding="utf-8"), args.edition)
    current = observations(html)
    for key, was in changes.items():
        print(key, was, "->", current.get(key))
    if args.write:
        path.write_text(html, encoding="utf-8")
