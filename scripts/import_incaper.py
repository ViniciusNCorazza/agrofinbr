"""Convert reviewed, local Sispreço PDFs to a private AgroFinBR market file."""

import argparse
import calendar
import hashlib
import json
import re
import subprocess
from collections import Counter, defaultdict
from pathlib import Path

from agrofinbr.market import SCHEMA, market_json

MANIFEST = Path(__file__).with_name("incaper_sources.json")
MONTHS = "janeiro fevereiro março abril maio junho julho agosto setembro outubro novembro dezembro".split()
MAX_BYTES = 2_000_000
CELL = re.compile(r"R\$ (?:\d{1,3}(?:\.\d{3})+|\d+),\d{2}|\*")


def products():
    """Exact product AND unit. In particular, 'Saca de 60' lacks a mass unit."""
    result = {}

    def add(code, name, unit, *labels):
        for label in labels:
            result[label.casefold()] = (code, "Incaper ES - " + name, "BRL/" + unit)

    for code, name in [
        ("banana_nanica", "Banana Nanica"), ("beterraba", "Beterraba"),
        ("cebola", "Cebola"), ("cenoura", "Cenoura"), ("chuchu", "Chuchu"),
        ("repolho", "Repolho"), ("tomate", "Tomate"), ("tilapia", "Tilápia"),
        ("mandioca", "Mandioca para mesa"),
    ]:
        add(code, name, "kg", name + " Kg", name + " quilograma")
    add("laranja_generica", "Laranja-pera", "kg", "Laranja-Pêra Kg", "Laranja-pera quilograma")
    for code, name in [
        ("milho", "Milho (em grão)"), ("feijao_preto", "Feijão Preto (em grão)"),
        ("feijao_cores", "Feijão Carioquinha (em grão)"), ("cafe_robusta", "Café Conilon T7"),
        ("cafe", "Café Arábica T6 Bebida Dura"), ("cafe", "Café Arábica T7 Bebida Rio"),
    ]:
        add(code, name, "sc60kg", name + " Saca 60 Kg")
    for code, name, unit, label in [
        ("mandioca", "Mandioca para indústria", "t", "Tonelada"),
        ("cana", "Cana-de-açúcar", "t", "Tonelada"),
        ("bezerro", "Bezerro (0-1 ano)", "cabeca", "Cabeça"),
        ("boi_magro", "Boi magro p/ engorda", "cabeca", "Cabeça"),
        ("boi", "Boi gordo", "@", "Arroba"),
        ("leite", "Leite vaca consumo", "L", "Litro"),
        ("leite", "Leite vaca", "L", "Litro"),
    ]:
        add(code, name, unit, name + " " + label)
    for grade in ("extra", "grande", "médio"):
        add("ovos", "Ovo de galinha " + grade, "dz",
            f"Ovo de galinha {grade} dz", f"Ovo galinha {grade} duzia")
    return result


PRODUCTS = products()


def monthly(text, period):
    """Read the published monthly column, never reconstruct it from rounded weeks."""
    year, month = map(int, period.split("-"))
    name = MONTHS[month - 1]
    header = " ".join(text.split())[:250].casefold()
    pattern = (
        rf"esp[ií]rito santo (?:{name} de {year}|{name[:3]}/{year % 100:02}) "
        r"preço médio \(r\$\) produtos unidades? semana 1 semana 2 semana 3 "
        r"semana 4 (?:semana 5|-) mensal\b"
    )
    if not re.search(pattern, header):
        raise ValueError(f"{period} — confira o período e o cabeçalho do boletim.")
    result = {}
    for raw in text.splitlines():
        line = " ".join(raw.split())
        label = re.split(r" R\$| \*", line, maxsplit=1)[0]
        key = PRODUCTS.get(label.casefold())
        if key is None:
            continue
        tail = line[len(label):].strip()
        cells = CELL.findall(tail)
        if len(cells) != 6 or " ".join(cells) != tail or key in result:
            raise ValueError(f"{period} — linha incompleta, ambígua ou duplicada em {label}.")
        result[key] = None if cells[-1] == "*" else cells[-1][3:].replace(".", "").replace(",", ".")
    if not result:
        raise ValueError(f"{period} — nenhuma linha compatível.")
    return result


def convert(folder):
    sources = json.loads(MANIFEST.read_text(encoding="utf-8"))
    periods = {item["sha256"]: month for month, item in sources.items()}
    series = defaultdict(list)
    counts = Counter()
    seen = set()
    for path in sorted(folder.iterdir()):
        if path.suffix.lower() != ".pdf" or not path.is_file() or path.is_symlink():
            continue
        with path.open("rb") as stream:
            raw = stream.read(MAX_BYTES + 1)
        period = periods.get(hashlib.sha256(raw).hexdigest())
        if period is None:
            counts["desconhecidos"] += 1
            continue
        if period in seen:
            counts["duplicados"] += 1
            continue
        seen.add(period)
        counts["boletins"] += 1
        # Only reviewed bytes reach Poppler. Neither filenames nor URLs are commands.
        pdf = subprocess.run(["pdftotext", "-layout", "-enc", "UTF-8", "-", "-"],
                             input=raw, capture_output=True, check=True, timeout=15)
        rows = monthly(pdf.stdout.decode("utf-8"), period)
        if len(rows) != sources[period]["matched"]:
            raise ValueError(f"{period} — a extração não preservou as linhas verificadas.")
        day = calendar.monthrange(*map(int, period.split("-")))[1]
        for key, price in rows.items():
            if price is None:
                counts["ausências marcadas"] += 1
            else:
                series[key].append([f"{period}-{day}", price])
                counts["preços"] += 1
    if not series:
        raise ValueError("Sem preços. Confira os PDFs originais indicados em incaper_sources.json.")
    counts["séries"] = len(series)
    counts["produtos"] = len({key[0] for key in series})
    rows = [[*key, "producer", "monthly", "local", sorted(points)]
            for key, points in sorted(series.items())]
    return market_json([SCHEMA, rows]), counts


def main():
    parser = argparse.ArgumentParser(description="Importe boletins locais do Incaper ES para Mercado.")
    parser.add_argument("folder", type=Path, help="Pasta dos PDFs originais do Sispreço")
    parser.add_argument("output", type=Path, help="Novo JSON privado, fora do repositório")
    parser.add_argument("--confirm-local-use", action="store_true", required=True,
                        help="Confirmo que posso usar os dados localmente. Não redistribuir.")
    args = parser.parse_args()
    try:
        payload, counts = convert(args.folder)
        with args.output.open("x", encoding="utf-8") as out:
            out.write(payload)
    except (ValueError, OSError, subprocess.SubprocessError) as exc:
        parser.exit(1, f"Falha na importação. Confira a pasta, pdftotext e a saída. {exc}\n")
    print(" · ".join(f"{name} {count}" for name, count in sorted(counts.items())))
    print("Abra o JSON em Mercado. O fim do mês identifica o período da média estadual.")


if __name__ == "__main__":
    main()
