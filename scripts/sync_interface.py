"""Compile shared navigation, styles and calculator fragments into self-contained pages."""
import argparse
import base64
from hashlib import sha256
import json
from pathlib import Path
import re

if __package__:
    from .guide_crops import GUIDED, KG_CROPS
else:
    from guide_crops import GUIDED, KG_CROPS

HERE = Path(__file__).resolve().parent
PARTS = HERE / "interface"
DOCS = HERE.parent / "docs"
EXAMPLES = ("integrado", "soja-pr", "laranja-pr", "fazenda", "arroz", "revenda", "estoque")
MENU = {
    "Propriedade": {"projeto": "Minha fazenda", "propriedade": "Resultado e patrimônio",
                    "comparar": "Comparar planos", "painel": "Painel e dados do IBGE"},
    "Mercado": {"mercado": "Preços e históricos", "mercado#relacoes": "Relações de troca"},
    "Produção": {"safra": "Planejar safra", "pecuaria": "Corte e leite", "custos": "Custos de produção",
                 "atividades": "Culturas e criações", "maquinas": "Máquinas", "planejamento": "Uso da terra"},
    "Financeiro": {"liquidez": "Fluxo de caixa", "investimentos": "Viabilidade e crédito",
                   "investimentos#credito-sazonal": "Crédito sazonal", "index#orcamento": "Orçamento por unidade"},
    "Riscos": {"hedge": "Proteger o preço", "decisoes": "Seguro e alimentação",
               "risco": "Simular perdas", "continuidade": "Risco conjunto e sucessão"},
}
LOGO = """<svg aria-hidden="true" viewBox="0 0 36 36" fill="none" stroke="#cff092" stroke-width="2.5" stroke-linecap="round">
<path d="M3 16Q17 16 28 30M3 23Q13 23 20 33M5 30L9 33M17 19Q24 15 33 15M23 23Q28 20 33 20M28 27L32 26"/>
<circle cx="18" cy="8" r="5" fill="#f7c66d" stroke="none"/></svg>"""


def nav(page):
    def link(key, label, cls=""):
        href = key.replace("#", ".html#") if "#" in key else key + ".html"
        current = ' aria-current="page"' if key == page else ""
        return f'<a href="{href}"{current}{cls}>{label}</a>'

    items = [link("index", "Início", ' class="home-link"')]
    for name, pages in MENU.items():
        active = ' class="current"' if page in pages else ""
        links = "".join(link(k, v) for k, v in pages.items())
        items.append(f'<details{active}><summary>{name}</summary><nav aria-label="{name}">{links}</nav></details>')
    return f"""<aside class="topbar"><div class="mast">
<a class="wordmark" href="index.html" aria-label="AgroFinBR · início">{LOGO}<span>AgroFin<b>BR</b></span></a>
<details id="nav-drawer" open><summary>Menu</summary><div class="menus">
{chr(10).join(items)}
</div></details></div></aside>"""


def digest(code):
    return "'sha256-" + base64.b64encode(sha256(code.encode()).digest()).decode() + "'"


def shared_season(html):
    """Reuse the exact credit and project implementations without a runtime import."""
    def part(page, start, end):
        text = (DOCS / (page + ".html")).read_text(encoding="utf-8").split("<script>", 1)[1]
        a = text.index(start)
        return text[a:text.index(end, a)]

    model = "".join((
        "const farmTools=(()=>{\nconst max=(a,b)=>a>b?a:b;\n",
        part("investimentos", "function bounded(", "function parseFlows("),
        part("investimentos", "function decimalUnits(", "function recoveries("),
        part("investimentos", "function seasonalFactors(", "function creditCash("),
        part("projeto", "function cash(", "function analyze("),
        part("projeto", "function formatMicro(", 'if(typeof document!=="undefined")'),
        "return {cash,formatMicro,preciseNumber,paymentCents,seasonalCredit};\n})();\n",
    ))
    before = re.search(r"<script>(.*?)</script>", html, re.S)[1]
    start = before.index("// BEGIN SHARED SEASON\n") + len("// BEGIN SHARED SEASON\n")
    after = before[:start] + model + before[before.index("// END SHARED SEASON", start):]
    assert html.count(digest(before)) == 1
    return html.replace(before, after, 1).replace(digest(before), digest(after))


def guide_examples():
    """Only the reviewed synthetic plans, never an uploaded report or arbitrary JSON."""
    def check_tokens(value):
        if isinstance(value, list):
            for item in value:
                check_tokens(item)
        elif value is not None and not (isinstance(value, str) and re.fullmatch(r"[a-zA-Z0-9_.-]*", value)):
            raise ValueError("Unexpected content in example plans.")

    plans = {}
    for name in EXAMPLES:
        path = HERE / "evaluation" / (name + ".json")
        data = json.loads(path.read_text(encoding="utf-8"))
        if not isinstance(data, list) or len(data) < 6 or data[1] != "demo":
            raise ValueError(f"Expected an example plan in {name}.")
        check_tokens(data)
        plans[name] = data
    return "const guideExamples=" + json.dumps(plans, separators=(",", ":")) + ";\n"


def crop_model():
    """Use the same product presentation and area basis on both pages."""
    panel = (DOCS / "painel.html").read_text(encoding="utf-8")
    crops = {sidra: [title, bool(permanent)] for title, sidra, permanent in re.findall(
        r'crop\("([^"<>]+)","(\d+)"(,true)?\)', panel)}
    if len(set(GUIDED.values())) != len(GUIDED) or not set(GUIDED.values()) <= crops.keys():
        raise ValueError("Duplicate or unknown guided PAM category")
    payload = {key: crops[sidra] for key, sidra in KG_CROPS.items()}
    return "const kgCrops=" + json.dumps(payload, ensure_ascii=False, separators=(",", ":")) + ";\n"


def shared_model(html, key, source=None):
    """Replace one delimited block only inside the reviewed primary script."""
    tag = key.upper().replace("_", " ")
    before = re.search(r"<script>(.*?)</script>", html, re.S)[1]
    start, end = f"// BEGIN {tag}\n", f"// END {tag}"
    assert before.count(start) == before.count(end) == 1
    i = before.index(start) + len(start)
    if source is None:
        source = (PARTS / (key + ".js")).read_text(encoding="utf-8")
    after = before[:i] + source + before[before.index(end, i):]
    assert html.count(digest(before)) == 1
    return html.replace(before, after, 1).replace(digest(before), digest(after))


def render(path):
    raw = path.read_text(encoding="utf-8")
    name = path.stem
    html = re.sub(r'<aside class="(?:sidebar|topbar)">.*?</aside>', lambda _: nav(name), raw, count=1, flags=re.S)
    style = (PARTS / "site.css").read_text(encoding="utf-8")
    if name == "index":
        style += (PARTS / "home.css").read_text(encoding="utf-8")
    html = re.sub(r'(?:/\* BEGIN INTERFACE \*/.*?/\* END INTERFACE \*/)?</style>',
                  lambda _: '/* BEGIN INTERFACE */\n' + style + '/* END INTERFACE */</style>', html, count=1, flags=re.S)
    if name in ("mercado", "hedge", "custos"):
        html = shared_model(html, "responsive_axes")
    if name in ("risco", "continuidade"):
        html = shared_model(html, "fixed_budget")
    if name == "safra":
        html = shared_season(html)
    if name == "projeto":
        html = shared_model(html, "kg_crops", crop_model())
        html = shared_model(html, "guide_examples", guide_examples())
    if name == "painel":
        mapping = {sidra: code for code, sidra in GUIDED.items()}
        model = "const guidedCrops=" + json.dumps(mapping, separators=(",", ":")) + ";\n"
        html = shared_model(html, "guided_crops", model)
    scripts = list(re.finditer(r"<script>(.*?)</script>", html, re.S))
    assert len(scripts) == (1 if name == "atividades" else 2)
    helper = "\n" + (PARTS / "navigation.js").read_text(encoding="utf-8")
    old = scripts[-1]
    html = html[:old.start(1)] + helper + html[old.end(1):]
    # Never authorize new arbitrary scripts. Only the reviewed navigation helper is updated.
    original = digest(old[1])
    assert html.count(original) == 1, path
    return html.replace(original, digest(helper))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    pages = sorted(DOCS.glob("*.html"))
    assert {p.stem for p in pages} == {"index"} | {k for m in MENU.values() for k in m if "#" not in k}
    for page in pages:
        content = render(page)
        if args.write:
            page.write_text(content, encoding="utf-8", newline="\n")
        elif content != page.read_text(encoding="utf-8"):
            raise SystemExit(f"Interface out of sync in {page.name}")
    print("Shared interface checked on", len(pages), "pages")


if __name__ == "__main__":
    main()
