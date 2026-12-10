"""Independent mathematical verification of every reference case in docs/review-protocol.md."""

from __future__ import annotations

from decimal import Decimal
from fractions import Fraction
import unittest

import agrofinbr
from agrofinbr.decision import (
    FeedIngredient,
    compare_metric,
    feed_budget,
    price_protection,
    yield_insurance,
)
from agrofinbr.planning import PlanActivity, ResourceLimit, optimize_farm_plan


class ReviewProtocolOracleTests(unittest.TestCase):
    def test_credit_reference_case(self) -> None:
        credit = agrofinbr.seasonal_credit(120000, 10, 12, 12, 3)
        self.assertEqual(
            [p.payment for p in credit.payments],
            [Decimal("52000"), Decimal("48000"), Decimal("44000")],
        )

    def test_insurance_reference_case(self) -> None:
        covered = yield_insurance(
            100, 60, 30, 150, 650000, 80, 140, 200000, 10000, 20000, covered_event=True
        )
        self.assertEqual(covered.guaranteed_yield, Decimal("48"))
        self.assertEqual(covered.gross_indemnity, Decimal("252000"))
        self.assertEqual(covered.indemnity, Decimal("200000"))

        excluded = yield_insurance(
            100, 60, 30, 150, 650000, 80, 140, 200000, 10000, 20000, covered_event=False
        )
        self.assertEqual(excluded.indemnity, Decimal("0"))

    def test_price_protection_reference_case(self) -> None:
        res = price_protection(
            4000, 110, 500000, 5000, 150, 120, 140, 5, futures_fees=1000, put_fees=500
        )
        self.assertEqual(res.physical_result, Decimal("-60000"))
        self.assertEqual(res.futures_net_adjustment, Decimal("149000"))
        self.assertEqual(res.futures_result, Decimal("89000"))
        self.assertTrue(res.exceeds_actual_sales)

    def test_feed_budget_reference_case(self) -> None:
        budget = feed_budget(
            [
                FeedIngredient(
                    Decimal("20"), Decimal("30"), Decimal("8"), Decimal("0.25"), Decimal("20")
                ),
                FeedIngredient(
                    Decimal("5"), Decimal("90"), Decimal("18"), Decimal("2"), Decimal("0")
                ),
            ],
            1,
        )
        self.assertEqual(budget.purchased_as_fed_kg_per_head_day, Decimal("30"))
        self.assertEqual(budget.dry_matter_kg_per_head_day, Decimal("10.5"))
        self.assertEqual(budget.crude_protein_kg_per_head_day, Decimal("1.29"))
        self.assertEqual(budget.cost_per_head_day, Decimal("16.25"))

    def test_benchmark_reference_case(self) -> None:
        comp = compare_metric("yield_kg_per_ha", "kg/ha", 3600, 3000)
        self.assertEqual(comp.absolute_difference, Decimal("600"))
        self.assertEqual(comp.difference_pct, Decimal("20"))

        missing = compare_metric("yield_kg_per_ha", "kg/ha", 3600, None)
        self.assertIsNone(missing.absolute_difference)
        self.assertIsNone(missing.difference_pct)

    def test_linear_planning_reference_case(self) -> None:
        plan = optimize_farm_plan(
            [
                PlanActivity("x", Fraction(1), Fraction(100), (Fraction(1), Fraction(0), Fraction(1))),
                PlanActivity("y", Fraction(1), Fraction(100), (Fraction(1), Fraction(1), Fraction(0))),
                PlanActivity("z", Fraction(1), Fraction(100), (Fraction(0), Fraction(1), Fraction(1))),
            ],
            [
                ResourceLimit("r1", Fraction(8)),
                ResourceLimit("r2", Fraction(10)),
                ResourceLimit("r3", Fraction(12)),
            ],
        )
        self.assertEqual(plan.status, "optimal")
        self.assertEqual(plan.objective_value, Fraction(15))
        self.assertEqual(plan.certified_upper_bound, Fraction(15))
        self.assertEqual(
            {a.code: a.units for a in plan.allocations},
            {"x": Fraction(5), "y": Fraction(3), "z": Fraction(7)},
        )


if __name__ == "__main__":
    unittest.main()
