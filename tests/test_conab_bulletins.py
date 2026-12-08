import unittest
from scripts.conab_bulletins import parse_table

# Synthetic values; only the layout mirrors the published table.
BASE = """PREÇO RECEBIDO PELO PRODUTOR – 06/07/26 a 10/07/26
Preços Semanais: Conab – Siagro em 13/07/2026
Produto UF Un Preço mínimo Preço médio semanal
ALGODÃO MT 15 KG 100,00 123,00 1,0% 2,0%
ARROZ RS 50 KG 60,00 70,00 1,0% 2,0%
CAFÉ ARÁBICA MG 60 KG 100,00 1.234,56 1,0% 2,0%
CAFÉ CONILLON ES 60 KG 100,00 999,99 1,0% 2,0%
FEIJÃO PRETO PR 60 KG 100,00 200,00 1,0% 2,0%
FEIJÃO CORES PR 60 KG 100,00 300,00 1,0% 2,0%
LEITE DE VACA SP L 1,00 2,00 1,0% 2,0%
RAIZ DE MANDIOCA BA T 100,00 500,00 1,0% 2,0%
               PR 60 KG 50,00 51,00 1,0% 2,0%
MILHO          MT 60 KG 50,00 52,00 1,0% 2,0%
               BA 60 KG 50,00 53,00 1,0% 2,0%
               BA 60 KG 70,00 120,00 1,0% 2,0%
SOJA           MT 60 KG 70,00 121,00 1,0% 2,0%
               RS 60 KG 70,00 122,00 1,0% 2,0%
TRIGO          PR 60 KG 70,00 80,00 1,0% 2,0%
               RS 60 KG 70,00 81,00 1,0% 2,0%
BOI MT 15 KG 310,00 -1,0% 2,0%
SUÍNO INTEGRADO SC KG 6,00 1,0% 2,0%
"""
class BulletinTests(unittest.TestCase):
    def test_reference_layout(self):
        d,v=parse_table(BASE)
        self.assertEqual(d,"2026-07-10")
        self.assertEqual(len(v),18)
        self.assertEqual(v["milho","MT","BRL/sc60kg"],"52.00")
        self.assertEqual(v["soja","MT","BRL/sc60kg"],"121.00")
        self.assertEqual(v["cafe","MG","BRL/sc60kg"],"1234.56")
        self.assertEqual(v["boi","MT","BRL/15kg"],"310.00")
    def test_incompatible_layout(self):
        for text in (BASE.replace("Siagro","other"),
                     BASE.replace("BOI MT 15 KG","BOI MT 60 KG"),
                     BASE.replace("MILHO          MT","MILHO          SP"),
                     BASE.replace("BOI MT 15 KG 310,00","BOI MT 15 KG 200,00 310,00")):
            with self.assertRaises(ValueError):
                parse_table(text)

    def test_wheat_merged_label(self):
        text=BASE.replace("TRIGO          PR 60 KG 70,00 80,00 1,0% 2,0%\n               RS", "               PR 60 KG 70,00 80,00 1,0% 2,0%\nTRIGO\n               RS")
        d,values=parse_table(text)
        self.assertEqual(values["trigo","PR","BRL/sc60kg"],"80.00")
        self.assertEqual(values["trigo","RS","BRL/sc60kg"],"81.00")
        with self.assertRaises(ValueError):
            parse_table(text.replace("TRIGO\n               RS","TRIGO\n               SP"))
