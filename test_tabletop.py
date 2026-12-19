import unittest
from unittest.mock import patch

from atlas import Evidence
from tabletop import evaluate


class TabletopTests(unittest.TestCase):
    def test_grid_and_evidence(self):
        report = evaluate()
        cases = report["cases"]
        self.assertEqual(len({(c["through"], c["service"]) for c in cases}), 36)
        self.assertEqual(report["counts"]["any_mention"]["FP"], 21)
        for case in cases:
            with self.subTest(case=case):
                self.assertEqual(
                    case["expected"] == "supported", bool(case["access_sources"])
                )
                self.assertIn(case["results"]["access_only"], ("TN", "TP"))

    def test_misclassification_and_omission_are_visible(self):
        wrong = Evidence(
            "2026-12-08",
            "access",
            "Online shopping and rewards",
            "Synthetic misclassification",
            "https://example.invalid",
        )
        with patch("tabletop.select", side_effect=[[], [wrong], [], []]):
            counts = evaluate()["counts"]["access_only"]
        self.assertEqual(counts["FP"], 5)
        self.assertEqual(counts["FN"], 4)
