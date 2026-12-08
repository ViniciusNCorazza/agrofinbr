import unittest
import json
from io import StringIO
from contextlib import redirect_stdout, redirect_stderr
from agrofinbr.cli import main

class CliTests(unittest.TestCase):
    def test_budget_output(self):
        out = StringIO()
        with redirect_stdout(out):
            code = main(['budget','1000','120','75','20000'])
        self.assertEqual(code, 0)
        self.assertEqual(json.loads(out.getvalue())['operating_result'], '25000')

    def test_invalid_input(self):
        err = StringIO()
        with redirect_stderr(err):
            code = main(['loan','10000','1','0'])
        self.assertEqual(code, 1)
        self.assertIn('months', err.getvalue())
