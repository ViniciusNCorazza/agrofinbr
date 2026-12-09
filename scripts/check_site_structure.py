"""Independent static site checks; no network, credentials or user files.

Complements rendered browser checks. An HTML parser validates the entire
published page inventory; Node verifies every inline script's syntax.
This is not a complete accessibility or security assessment.
"""
import base64
import hashlib
from html.parser import HTMLParser
from pathlib import Path
import subprocess
from urllib.parse import unquote, urlsplit

ROOT = Path(__file__).resolve().parents[1] / "docs"


class Page(HTMLParser):
    def __init__(self, filename):
        super().__init__(convert_charrefs=True)
        self.filename = filename
        self.ids = []
        self.labels = []
        self.links = []
        self.policies = []
        self.scripts = []
        self.current_script = None
        self.h1 = 0
        self.titles = 0
        self.lang = None
        self.viewport = False
        self.first_link = None
        self.skip_targets = []
        self.main_count = 0

    def require(self, condition, message):
        if not condition:
            raise ValueError(f"{self.filename}: {message}")

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        self.require(not any(k.startswith("on") for k in a), "inline event handler")
        self.require(tag not in {"iframe", "object", "embed", "base"}, "unexpected embedded resource")
        if "id" in a:
            self.require(bool(a["id"]), "empty ID")
            self.ids.append(a["id"])
        if tag == "html":
            self.lang = a.get("lang")
        elif tag == "title":
            self.titles += 1
        elif tag == "main":
            self.main_count += 1
        elif tag == "h1":
            self.h1 += 1
            if a.get("id") == "conteudo-principal":
                self.skip_targets.append(a.get("tabindex"))
        elif tag == "meta":
            if (a.get("http-equiv") or "").lower() == "content-security-policy":
                self.policies.append(a.get("content", ""))
            if (a.get("name") or "").lower() == "viewport":
                self.viewport = "width=device-width" in (a.get("content") or "")
        elif tag == "script":
            self.require(not a.get("src") and self.current_script is None, "external or nested script")
            self.current_script = []
        elif tag == "a" and "href" in a:
            self.links.append(a["href"])
            if self.first_link is None:
                self.first_link = (a.get("id"), a["href"])
        elif tag == "label" and "for" in a:
            self.labels.append(a["for"])
        elif tag == "form":
            self.require(not a.get("action"), "form posts outside the local page")
        elif tag == "link":
            self.require(not a.get("href"), "unexpected external stylesheet/resource")
        if tag != "script" and a.get("src"):
            self.require(a["src"].startswith("data:"), "unexpected loaded resource")

    def handle_endtag(self, tag):
        if tag == "script" and self.current_script is not None:
            self.scripts.append("".join(self.current_script))
            self.current_script = None

    def handle_data(self, data):
        if self.current_script is not None:
            self.current_script.append(data)

    def verify(self):
        self.require(self.lang == "pt-BR" and self.h1 == 1 and self.titles == 1 and self.viewport,
                     "missing language, title, primary heading or mobile viewport")
        self.require(self.main_count == 1 and self.skip_targets == ["-1"]
                     and self.first_link == ("skip-main", "#conteudo-principal"),
                     "missing primary landmark or keyboard skip link")
        self.require(len(set(self.ids)) == len(self.ids), "duplicate static IDs")
        self.require(set(self.labels) <= set(self.ids), "label points to absent static control")
        self.require(len(self.policies) == 1 and self.current_script is None, "missing/duplicate CSP or unfinished script")
        directives = [s.strip().split() for s in self.policies[0].split(";") if s.strip()]
        policy = {p[0]: p[1:] for p in directives}
        self.require(len(policy) == len(directives), "duplicate CSP directive")
        for key in ("default-src", "object-src", "base-uri", "form-action"):
            self.require(policy.get(key) == ["'none'"], f"unexpected {key} policy")
        self.require(policy.get("connect-src") == (["'self'"] if self.filename == "mercado.html" else ["'none'"]),
                     "unexpected network policy")
        hashes = ["'sha256-" + base64.b64encode(hashlib.sha256(s.encode("utf-8")).digest()).decode("ascii") + "'"
                  for s in self.scripts]
        self.require(sorted(policy.get("script-src", [])) == sorted(hashes) or
                     (not hashes and policy.get("script-src") == ["'none'"]), "CSP script hashes differ from actual scripts")
        for script in self.scripts:
            result = subprocess.run(["node", "--check", "-"], input=script,
                                    text=True, capture_output=True, timeout=30)
            self.require(result.returncode == 0, "JavaScript syntax check failed")


def main():
    pages = {}
    for path in sorted(ROOT.glob("*.html")):
        page = Page(path.name)
        page.feed(path.read_text(encoding="utf-8"))
        page.close()
        page.verify()
        pages[path.name] = page
    if not pages:
        raise ValueError("No published pages found.")
    links = 0
    for page in pages.values():
        for href in page.links:
            u = urlsplit(href)
            if u.scheme in ("http", "https"):
                page.require(bool(u.netloc), "invalid external link")
                continue  # no external network or availability assertion
            page.require(not u.scheme and not u.netloc, "unexpected link scheme")
            path = (ROOT / unquote(u.path or page.filename)).resolve()
            page.require(path.is_relative_to(ROOT) and path.is_file(), "missing local link destination")
            if u.fragment and path.suffix == ".html":
                page.require(path.name in pages and unquote(u.fragment) in pages[path.name].ids,
                             "missing local link anchor")
            links += 1
    print(f"Static site audit: {len(pages)} pages, {sum(len(p.scripts) for p in pages.values())} inline scripts, "
          f"{links} local links, {sum(len(p.labels) for p in pages.values())} explicit labels, "
          "unique IDs, CSP hashes, syntax, skip links and local targets passed.")


if __name__ == "__main__":
    main()
