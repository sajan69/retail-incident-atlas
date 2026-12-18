import unittest
from datetime import date

from atlas import select
from impact import matrix, render


class ImpactTests(unittest.TestCase):
    def test_shutdown_is_not_brand_level_data_access(self):
        cells = matrix(select(date(2026, 12, 16)))
        self.assertEqual(
            [s for s, c in cells.items() if c["access"]], ["Customer database"]
        )
        for service in (
            "BIG W online",
            "MILKRUN",
            "Woolworths AU online",
            "Woolworths NZ online",
        ):
            self.assertEqual(len(cells[service]["containment"]), 1)
            self.assertFalse(cells[service]["operations"])
        self.assertEqual(
            [r.published for r in cells["Everyday Rewards"]["containment"]],
            ["2026-12-04", "2026-12-08"],
        )

    def test_window_excludes_later_services_and_earlier_claims(self):
        report = render(date(2026, 12, 14), date(2026, 12, 8))
        self.assertIn("| Group eCommerce | Unknown | Unknown | [2026-12-14]", report)
        self.assertNotIn("MILKRUN", report)
        self.assertNotIn("cancelled orders", report)
        self.assertNotIn("14 million", report)

    def test_empty_window_does_not_invent_service_rows(self):
        self.assertIn("No matching disclosures", render(date(2026, 12, 3)))
        with self.assertRaises(ValueError):
            render(date(2026, 12, 3), date(2026, 12, 4))
