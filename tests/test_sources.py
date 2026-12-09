import unittest
from unittest.mock import patch
from importlib import import_module
from urllib.parse import urlparse, parse_qs
from datetime import date
from decimal import Decimal
from agrofinbr import sgs, sidra, DataSourceError

class SourceTests(unittest.TestCase):
    @patch('agrofinbr.bcb.get_json')
    def test_sgs_sort_and_units(self, http):
        http.return_value = [{'data':'02/01/2024','valor':'11.75'}, {'data':'01/01/2024','valor':'11.75'}]
        rows = sgs('selic_meta', '2024-01-01', '2024-01-02')
        self.assertEqual(rows[0].date, date(2024,1,1))
        self.assertEqual(rows[0].value, Decimal('11.75'))
        self.assertEqual(rows[0].unit, '% a.a.')
        self.assertIn('bcdata.sgs.432', http.call_args.args[0])

    @patch('agrofinbr.bcb.get_json', return_value=[])
    def test_sgs_windows(self, http):
        self.assertEqual(sgs(432, '2010-02-01', '2020-02-01'), [])
        self.assertEqual(http.call_count, 2)
        q1, q2 = [parse_qs(urlparse(c.args[0]).query) for c in http.call_args_list]
        self.assertEqual(q1['dataFinal'], ['31/12/2019'])
        self.assertEqual(q2['dataInicial'], ['01/01/2020'])

    @patch('agrofinbr.bcb.get_json', return_value={'error':'invalid'})
    def test_sgs_bad_payload(self, http):
        with self.assertRaises(DataSourceError):
            sgs(1, '2024-01-01', '2024-01-02')

    @patch('agrofinbr.bcb.get_json', return_value=[{'data':'03/01/2024','valor':'NaN'}])
    def test_sgs_invalid_value(self, http):
        with self.assertRaises(DataSourceError):
            sgs(1, '2024-01-01', '2024-01-04')

    def test_sgs_input(self):
        with self.assertRaises(ValueError):
            sgs(1, '2024-01-02', '2024-01-01')
        with self.assertRaises(ValueError):
            sgs('invalid', '2024-01-01', '2024-01-02')

    @patch.object(import_module('agrofinbr.sidra'), 'get_json')
    def test_sidra_preserves_units_and_missing(self, http):
        http.return_value = [{'V':'Valor','MN':'Unidade de Medida','D1N':'Brasil'}, {'V':'123.4','MN':'Toneladas','D1N':'Brasil'}, {'V':'...','MN':'Toneladas','D1N':'Brasil'}, {'V':'0','MN':'Toneladas','D1N':'Brasil'}]
        rows = sidra('t/1612/n1/all/v/all/p/2024/c81/all')
        self.assertEqual(rows[0].value, Decimal('123.4'))
        self.assertEqual(rows[0].unit, 'Toneladas')
        self.assertEqual(rows[0].labels['V'], 'Valor')
        self.assertEqual(rows[1].raw_value, '...')
        self.assertIsNone(rows[1].value)
        self.assertEqual(rows[2].value, 0)
        self.assertTrue(http.call_args.args[0].startswith('https://apisidra.ibge.gov.br/values/'))

    @patch.object(import_module('agrofinbr.sidra'), 'get_json')
    def test_sidra_malformed_types_are_not_missing_observations(self, http):
        header = {"V":"Valor","MN":"Unidade de Medida"}
        for row in ({"V":None,"MN":"kg"}, {"V":True,"MN":"kg"},
                    {"V":12.5,"MN":"kg"}, {"V":{},"MN":"kg"},
                    {"V":"10","MN":None}, {"V":"10","MN":["kg"]}):
            http.return_value = [header, row]
            with self.subTest(row=row), self.assertRaises(DataSourceError):
                sidra('t/1612/n1/all')

    @patch.object(import_module('agrofinbr.sidra'), 'get_json', return_value={'message':'error'})
    def test_sidra_bad_payload(self, http):
        with self.assertRaises(DataSourceError):
            sidra('t/1612/n1/all')

    def test_sidra_input(self):
        for path in ('https://example.com', '../private', 't/1612/../test'):
            with self.subTest(path=path), self.assertRaises(ValueError):
                sidra(path)
