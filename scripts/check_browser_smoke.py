"""Check initial rendered results using a real, locally installed Chromium.

Only repository HTML files are opened, in an ephemeral browser profile.
No private data, external pages, login or browser credentials are used.
"""
import re
from html.parser import HTMLParser
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import time


class VisibleText(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.hidden = 0
        self.parts = []

    def handle_starttag(self, tag, attrs):
        if tag in ("script", "style", "noscript"):
            self.hidden += 1

    def handle_endtag(self, tag):
        if tag in ("script", "style", "noscript"):
            self.hidden = max(0, self.hidden - 1)

    def handle_data(self, data):
        if not self.hidden:
            self.parts.append(data)

    def content(self):
        return re.sub(r"\s+", " ", " ".join(self.parts))


PAGES = {
    "atividades.html": ("Atividades produtivas", "Soja", "Milho"),
    "mercado.html": ("Mercado agropecuário e ciclos", "372,45", "30/11/2026", "Histórico observado"),
    "hedge.html": ("Hedge agropecuário: proteger preço e margem", "64.400,00", "34.700,00", "81.100,00"),
    "comparar.html": ("Comparar cenários da propriedade", "6.000,00", "445.000,00", "Premissas que podem mudar a comparação"),
    "continuidade.html": ("Risco conjunto e continuidade patrimonial", "445.000,00", "Resultado médio", "Frequência de prejuízo"),
    "decisoes.html": ("Proteção, alimentação e comparação", "20.000,00", "89.000,00", "48.750,00"),
    "projeto.html": ("Projeto integrado de caixa", "614.000,00", "255.000,00", "2027-01"),
    "safra.html": ("Minha safra vai dar resultado?", "250.000,00", "52.000,00", "108,33"),
    "planejamento.html": ("Planejamento de recursos e uso da terra", "87.428,57", "2.500,00", "612000/7"),
    "maquinas.html": ("Máquinas agrícolas: custo e capacidade", "R$ 123.400,00", "R$ 127.000,00", "464 h"),
    "propriedade.html": ("Propriedade integrada e diagnóstico financeiro", "R$ 540.000,00", "R$ 110.000,00", "R$ 700.000,00"),
    "custos.html": ("Custos econômicos da atividade rural", "R$ 128.000,00", "R$ 28.000,00", "R$ 7.000,00"),
    "painel.html": ("Painel agrofinanceiro", "Soja — Minas Gerais", "7.740.542", "3.404,77"),
    "index.html": ("R$ 25.000,00", "R$ 8.400,00"),
    "pecuaria.html": ("R$ 63.880,36", "R$ 17.500,00"),
    "investimentos.html": ("Primeira parcela", "Última parcela", "Fluxo detalhado"),
    "liquidez.html": ("R$ 9.000,00", "R$ 4.500,00", "2x"),
    "risco.html": ("10.000 simulações por sistema", "Resultado médio", "R$ 20.691,37"),
}


def render_page(browser, root, page):
    """Retry one process timeout only, never a failed content assertion."""
    for attempt in (1, 2):
        with tempfile.TemporaryDirectory(prefix="agrofinbr-browser-") as profile:
            args = [browser, "--headless=new", "--disable-gpu", "--disable-dev-shm-usage",
                    "--disable-background-networking", "--disable-component-update",
                    "--no-first-run", "--no-default-browser-check", "--disable-extensions",
                    "--user-data-dir=" + profile, "--dump-dom", (root / page).as_uri()]
            started = time.monotonic()
            try:
                run = subprocess.run(args, capture_output=True, text=True,
                                     check=True, timeout=35)
            except subprocess.TimeoutExpired:
                print(f"Browser process timeout: {page}, attempt {attempt}/2, 35 s.",
                      file=sys.stderr, flush=True)
                if attempt == 2:
                    raise
                continue
            except subprocess.CalledProcessError as exc:
                # Do not print full process output or ephemeral profile paths.
                print(f"Browser process exit: {page}, return code {exc.returncode}.",
                      file=sys.stderr, flush=True)
                raise
            except OSError as exc:
                print(f"Browser process start error: {page}, errno {exc.errno}.",
                      file=sys.stderr, flush=True)
                raise
            elapsed = time.monotonic() - started
            print(f"Browser process completed: {page}, attempt {attempt}/2, {elapsed:.2f} s.",
                  flush=True)
            return run
    raise AssertionError("Unreachable retry state")


def main():
    browser = next((p for name in ("google-chrome", "chromium", "chromium-browser")
                    if (p := shutil.which(name))), None)
    if not browser:
        print("Real browser unavailable; browser smoke test cannot run.", file=sys.stderr)
        return 1
    root = Path(__file__).resolve().parents[1] / "docs"
    if set(PAGES) != {p.name for p in root.glob("*.html")}:
        print("Browser smoke coverage differs from the page inventory.", file=sys.stderr)
        return 1
    for page, expected in PAGES.items():
        try:
            run = render_page(browser, root, page)
        except (subprocess.SubprocessError, OSError):
            print(f"Real browser failed on {page}.", file=sys.stderr)
            return 1
        parser = VisibleText()
        parser.feed(run.stdout)
        text = parser.content()
        missing = [x for x in expected if x not in text]
        if missing:
            print(f"Expected rendered values missing on {page}: {missing!r}.", file=sys.stderr)
            return 1
        # Chrome may report unrelated system warnings, but a policy violation
        # for the application's inline scripts is a meaningful regression.
        if "Refused to execute inline script" in run.stderr:
            print(f"Inline script blocked by CSP on {page}.", file=sys.stderr)
            return 1
        print(f"Real browser initial render: {page} passed.")
    print(f"Real browser smoke test: {len(PAGES)} local pages passed.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
