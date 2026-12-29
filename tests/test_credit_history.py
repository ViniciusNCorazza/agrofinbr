"""BCB monthly credit in the offline dashboard. No live requests."""
import unittest
from unittest.mock import patch

from agrofinbr.bcb import SERIES
from scripts import check_production_history as history


def sgs_row(month, value):
    return {"data": f"01/{month[5:]}/{month[:4]}", "valor": str(value)}


@unittest.skipUnless((history.DOCS / "painel.html").exists(), "Requires the dashboard")
class CreditHistoryTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.early = history.embedded("painel", "CREDIT_EARLY")
        cls.credit = history.embedded("painel", "CREDIT")

    def test_verified_coverage_and_no_fabricated_flows(self):
        with patch.object(history, "get_json") as fetch:
            history.check_credit(False)
            fetch.assert_not_called()
        self.assertEqual((len(self.early), len(self.credit)), (48, 189))
        self.assertEqual(self.early[0], ["2007-03", 43997])
        self.assertEqual(self.early[-1], ["2011-02", 65622])
        self.assertEqual(self.credit[0], ["2011-03", 2562, 66705])
        self.assertEqual(self.credit[-4:], [
            ["2026-08", 20661, 561301], ["2026-09", 19857, 550873],
            ["2026-10", 16242, 550049], ["2026-11", 13550, 546591],
        ])

    def test_rejects_wrong_units_codes_and_changes_in_either_vector(self):
        for key, wrong in (("rural_credit_pf_originations", (20701, "BRL")),
                           ("rural_credit_pf_balance", (20701, "BRL million"))):
            with patch.dict(SERIES, {key: wrong}), self.assertRaisesRegex(ValueError, "code and unit"):
                history.check_credit(False)
        for idx, original in enumerate((self.early, self.credit)):
            month, *amounts = original[0]
            changes = [original[:-1], [original[1], *original[1:]],
                       [["2007-13", *amounts], *original[1:]],
                       [[month, *amounts, 0], *original[1:]]]
            for value in (None, False, -1, float(amounts[0]), amounts[0] + 1):
                changes.append([[month, value, *amounts[1:]], *original[1:]])
            for altered in changes:
                vectors = [self.early, self.credit]
                vectors[idx] = altered
                with patch.object(history, "embedded", side_effect=vectors), self.assertRaises(ValueError):
                    history.check_credit(False)

    def test_online_compares_both_codes_including_earlier_balances(self):
        flows = [sgs_row(m, v) for m, v, _ in self.credit]
        balances = [sgs_row(m, v) for m, v in self.early] + [sgs_row(m, v) for m, _, v in self.credit]
        future = sgs_row("2026-12", 111)
        with patch.object(history, "get_json", side_effect=[flows[::-1], [*balances, future]]) as fetch:
            history.check_credit(True)
        self.assertEqual([call.args for call in fetch.call_args_list],
                         [(f"https://api.bcb.gov.br/dados/serie/bcdata.sgs.{code}/dados?formato=json", 45)
                          for code in (20701, 20609)])
        for bad in (balances[1:], [sgs_row("2007-03", 43998), *balances[1:]]):
            with patch.object(history, "get_json", side_effect=[flows, bad]), self.assertRaisesRegex(ValueError, "20609"):
                history.check_credit(True)

    def test_old_october_revision_cannot_replace_current_observations(self):
        # Snapshot verified on 2026-12-22 before the BCB revision.
        for code, column, old in ((20701, 1, 17778), (20609, 2, 550452)):
            expected = {row[0]: row[column] for row in self.credit if row[0] == "2026-10"}
            with self.subTest(code=code), self.assertRaisesRegex(ValueError, "revision at 2026-10"):
                history._verify_sgs_credit([sgs_row("2026-10", old)], code, expected)

    def test_duplicate_gap_bad_date_or_malformed_value_rejected(self):
        expected = {"2026-10": 17778}
        good = sgs_row("2026-10", 17778)
        invalid = [None, [], [good, good], [None], [dict(good, unidade="BRL")],
                   [sgs_row("2026-09", 17778)]]
        invalid.extend([dict(good, data=d)] for d in ("02/10/2026", "01/13/2026", "01/1/2026"))
        invalid.extend([dict(good, valor=v)] for v in ("", None, 17778, "1e2", "-1", "17778\n"))
        for bad in invalid:
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                history._verify_sgs_credit(bad, 20701, expected)
