"""Synthetic Sispreço rows. No network, real quotes or Poppler needed in CI."""

import hashlib
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
from urllib.parse import urlsplit

from scripts import import_incaper as source

HEADER = """Espírito Santo
fev/24
Preço Médio (R$)
Produtos Unidade Semana 1 Semana 2 Semana 3 Semana 4 - Mensal
"""
ROW = "Chuchu Kg R$ 1,00 * R$ 2,00 R$ 3,00 * R$ 1,99"


class IncaperTests(unittest.TestCase):
    def test_manifest(self):
        manifest = json.loads(source.MANIFEST.read_text(encoding="utf-8"))
        self.assertEqual(len(manifest), 67)
        self.assertEqual(sum(item["matched"] for item in manifest.values()), 1565)
        self.assertEqual(len({item["sha256"] for item in manifest.values()}), len(manifest))
        for period, entry in manifest.items():
            self.assertRegex(period, r"^20\d\d-(0[1-9]|1[0-2])$")
            self.assertRegex(entry["sha256"], r"^[0-9a-f]{64}$")
            url = urlsplit(entry["url"])
            self.assertEqual((url.scheme, url.netloc), ("https", "incaper.es.gov.br"))
        for period in ("2022-02", "2024-03", "2025-08"):
            self.assertNotIn(period, manifest)

    def test_units_and_grade(self):
        header = ("Espirito Santo Março de 2026 Preço Médio (R$) Produtos Unidades "
                  "Semana 1 Semana 2 Semana 3 Semana 4 Semana 5 Mensal\n")
        rows = source.monthly(header + "\n".join([
            "Mandioca para indústria Tonelada * * * * * R$ 1.345,67",
            "Mandioca para mesa quilograma * * * * * R$ 1,20",
            "Café Arábica T6 Bebida Dura Saca 60 Kg * * * * * R$ 850,00",
            "Café Arábica T7 Bebida Rio Saca 60 Kg * * * * * R$ 750,00",
            "Milho (em grão) Saca de 60 * * * * * R$ 95,00",
            "Milho (forrageira para corte) Tonelada * * * * * R$ 95,00",
            "Boi magro p/ engorda cabeça * * * * * *",
        ]), "2026-03")
        self.assertEqual([(key[0], key[2], value) for key, value in rows.items()], [
            ("mandioca", "BRL/t", "1345.67"), ("mandioca", "BRL/kg", "1.20"),
            ("cafe", "BRL/sc60kg", "850.00"), ("cafe", "BRL/sc60kg", "750.00"),
            ("boi_magro", "BRL/cabeca", None),
        ])

    def test_rejects_shifted_duplicated_or_wrong_period(self):
        for text in [HEADER + ROW + "\n" + ROW, HEADER + ROW + " *", HEADER + ROW[:-8],
                     HEADER + ROW.replace("1,99", "1.99"), HEADER.replace("24", "23") + ROW,
                     HEADER.replace("Mensal", "Anual") + ROW, HEADER + ROW.replace("Kg", "Cx")]:
            with self.subTest(text=text), self.assertRaises(ValueError):
                source.monthly(text, "2024-02")

    @patch.object(source.subprocess, "run")
    def test_verify_before_extract_and_validate_before_write(self, run):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            reviewed = b"synthetic"
            manifest = root / "sources.json"
            manifest.write_text(json.dumps({"2024-02": {
                "sha256": hashlib.sha256(reviewed).hexdigest(), "matched": 2,
            }}), encoding="utf-8")
            (root / "unknown.pdf").write_bytes(b"changed")
            with patch.object(source, "MANIFEST", manifest):
                with self.assertRaises(ValueError):
                    source.convert(root)
                run.assert_not_called()
                for name in ("a.pdf", "copy.PDF"):
                    (root / name).write_bytes(reviewed)
                content = HEADER + ROW + "\nCenoura Kg R$ 2,00 * * * * *"
                run.return_value.stdout = content.encode()
                payload, counts = source.convert(root)
                run.assert_called_once()
                self.assertEqual(run.call_args.kwargs["input"], reviewed)
                self.assertEqual(counts["duplicados"], 1)
                self.assertEqual(counts["desconhecidos"], 1)
                self.assertEqual(counts["ausências marcadas"], 1)
                self.assertEqual(json.loads(payload), [source.SCHEMA, [
                    ["chuchu", "Incaper ES - Chuchu", "BRL/kg", "producer", "monthly",
                     "local", [["2024-02-29", "1.99"]]]]])
                for invalid in (HEADER + ROW, content.replace("1,99", "0,00")):
                    run.return_value.stdout = invalid.encode()
                    with self.assertRaises(ValueError):
                        source.convert(root)
