"""Cross-check dashboard cow counts against the reviewed guide, without network."""
import unittest
from unittest.mock import patch

from scripts import check_production_history as history


@unittest.skipUnless((history.DOCS / "painel.html").exists(), "Requires the dashboard")
class PpmCowsTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.production = history.embedded("painel", "PRODUCTION")
        cls.cows = history.embedded("painel", "PPM_COWS")
        cls.dairy = history.embedded("projeto", "DAIRY")

    def test_complete_reference_and_no_new_requests(self):
        with patch.object(history, "collect_cows", return_value=self.cows) as collect:
            history.check_dairy(self.production)
            collect.assert_not_called()
            history.check_dairy(self.production, online=True)
            collect.assert_called_once()
        self.assertEqual(set(self.cows), history.UF_CODES | {"1"})
        self.assertEqual(self.cows["1"].split(",")[-1], "14681416")
        self.assertEqual(sum(series.split(",").count("") for series in self.cows.values()), 21)

    def test_offline_rejects_changed_count_gap_period_or_territory(self):
        changes = [
            {**self.cows, "1": self.cows["1"].replace("14681416", "14681417")},
            {**self.cows, "17": "0" + self.cows["17"]},
            {**self.cows, "14": self.cows["14"].split(",", 1)[1]},
            {**self.cows, "99": self.cows["31"]},
            {k: v for k, v in self.cows.items() if k != "31"},
        ]
        for i, altered in enumerate(changes):
            with self.subTest(i=i), patch.object(history, "embedded", side_effect=[self.dairy, altered]):
                with self.assertRaisesRegex(ValueError, "PPM 94"):
                    history.check_dairy(self.production)
