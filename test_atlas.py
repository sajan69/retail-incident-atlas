import json
import unittest
from datetime import date

from atlas import brief


class EvidenceTests(unittest.TestCase):
    def test_no_hindsight(self):
        report = brief(date(2026, 12, 8))
        self.assertIn("BIG W", report)
        self.assertNotIn("Distribution", report)
        self.assertNotIn("20261214", report)
        self.assertEqual(report.count("#page=2"), 3)

    def test_shutdown_is_not_access_evidence(self):
        report = brief(date(2026, 12, 16), "access")
        self.assertNotIn("BIG W", report)
        self.assertIn("still being assessed", report)
        self.assertEqual(report.count("#page=2"), 1)

    def test_empty_window_is_explicit(self):
        self.assertIn("No matching", brief(date(2026, 12, 3)))

    def test_handover_only_includes_new_disclosures(self):
        report = brief(date(2026, 12, 14), after=date(2026, 12, 8))
        self.assertNotIn("BIG W", report)
        self.assertNotIn("Fulfilment", report)
        self.assertIn("077t1md67r9rgq.pdf#page=2", report)
        self.assertEqual(report.count("#page=2"), 1)

    def test_same_day_has_no_new_evidence(self):
        day = date(2026, 12, 4)
        self.assertIn("No matching", brief(day, after=day))

    def test_reversed_window_is_an_error(self):
        with self.assertRaises(ValueError):
            brief(date(2026, 12, 8), after=date(2026, 12, 14))

    def test_export_keeps_only_in_window_sources(self):
        end = date(2026, 12, 14)
        start = date(2026, 12, 4)
        data = json.loads(brief(end, "containment", after=start, as_json=True))
        self.assertEqual(data["after"], "2026-12-04")
        self.assertEqual(data["through"], "2026-12-14")
        (row,) = data["observations"]
        self.assertEqual(row["published"], "2026-12-08")
        self.assertIn("077ly3k78h6261.pdf", row["source_url"])
        self.assertEqual(row["page"], 2)
        markdown = brief(end, "containment", after=start)
        self.assertIn(row["summary"], markdown)
        self.assertIn(row["source_url"], markdown)

    def test_empty_export_preserves_filter(self):
        day = date(2026, 12, 8)
        data = json.loads(brief(day, "operations", as_json=True))
        self.assertEqual(data["observations"], [])
        self.assertEqual(data["category"], "operations")
