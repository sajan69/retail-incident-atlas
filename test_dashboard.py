import unittest
from datetime import date
from pathlib import Path
from tempfile import TemporaryDirectory

from atlas import SOURCES, brief, select
from dashboard import build, filename


class SnapshotTests(unittest.TestCase):
    def test_snapshots_exclude_future_claims_and_source_links(self):
        with TemporaryDirectory() as tmp:
            root = Path(tmp) / "report"
            build(root)
            for day in SOURCES:
                cutoff = date.fromisoformat(day)
                page = (root / filename(day)).read_text(encoding="utf-8")
                for row in select(date.max):
                    expected = row.published <= day
                    self.assertEqual(row.summary in page, expected)
                    self.assertEqual(
                        f"{row.source_url}#page={row.page}" in page, expected
                    )
                self.assertEqual(
                    (root / f"{day}.md").read_text(encoding="utf-8"), brief(cutoff)
                )

    def test_existing_report_is_never_replaced(self):
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            index = root / "index.html"
            index.write_text("existing report", encoding="utf-8")
            with self.assertRaises(FileExistsError):
                build(root)
            self.assertEqual(index.read_text(encoding="utf-8"), "existing report")
