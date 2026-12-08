import unittest
from decimal import Decimal as D
from copy import deepcopy
from agrofinbr import (seasonal_credit, seasonal_schedule_csv, apply_debt_schedule,
                       parse_debt_schedule, analyze_project)
from test_project import sample


class DebtScheduleTests(unittest.TestCase):
    def test_all_payments_and_future_tail(self):
        p=sample()
        s=seasonal_schedule_csv(seasonal_credit(120000,10,12,12,3),
                                "2026-01",include_disbursement=True)
        self.assertEqual(len(parse_debt_schedule(s)),36)
        updated=apply_debt_schedule(p,"credito_1",s)
        r=analyze_project(updated)
        self.assertEqual(r.periods[0].base.closing_cash,614000)
        self.assertEqual(r.periods[0].known_future_debt_service,92000)
        self.assertEqual(r.periods[1].base.debt_service,48000)
        self.assertEqual(r.periods[1].known_future_debt_service,44000)
        self.assertEqual(updated,apply_debt_schedule(updated,"credito_1",s))
        self.assertEqual(p[0],"agrofinbr-project-v1")

    def test_overlap_and_incomplete(self):
        p=sample()
        s=seasonal_schedule_csv(seasonal_credit(100,0,12,12,3),
                                "2026-01",include_disbursement=False)
        for date in ("2026-12","2028-01"):
            b=deepcopy(p);b[1][1][0]=date
            with self.assertRaises(ValueError): apply_debt_schedule(b,"novo",s)
        with self.assertRaises(ValueError): apply_debt_schedule(p,"safra_1",s)
        with self.assertRaises(ValueError): parse_debt_schedule(s.replace("2026-02","2026-03"))
        with self.assertRaises(ValueError): parse_debt_schedule(s.replace("0.00","=1+1",1))
        with self.assertRaises(ValueError): apply_debt_schedule(p,"novo",s.replace("2026-01","2025-01"))

    def test_zero_and_rounding(self):
        s=seasonal_schedule_csv(seasonal_credit(100,0,1,1,3),"2026-12",
                                include_disbursement=False)
        rows=parse_debt_schedule(s)
        self.assertEqual([x[1] for x in rows],[D("33.33")]*3)
        self.assertEqual(sum(x[2] for x in rows),0)
        # Row-level simulated payment rounding, not contractual final adjustment.
        self.assertEqual(sum(x[1] for x in rows),D("99.99"))
