"""Offline checks for the citation set sent to the network link checker."""

import json
import re
import unittest
from collections import Counter
from datetime import date

from atlas import SOURCES, brief


class CitationTests(unittest.TestCase):
    def test_every_publication_reaches_the_rendered_brief(self):
        end = date.fromisoformat(max(SOURCES))
        records = json.loads(brief(end, as_json=True))["observations"]
        self.assertEqual({row["published"] for row in records}, set(SOURCES))
        expected = Counter()
        for row in records:
            self.assertGreater(row["page"], 0)
            url = SOURCES[row["published"]]
            self.assertEqual(row["source_url"], url)
            expected[f"{url}#page={row['page']}"] += 1
        actual = re.findall(r"\]\((https://[^)]+)\)", brief(end))
        self.assertEqual(Counter(actual), expected)
