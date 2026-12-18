from datetime import date
from pathlib import Path
from tempfile import TemporaryDirectory

from playwright.sync_api import sync_playwright

from atlas import SOURCES, brief, select
from dashboard import build

with TemporaryDirectory() as d, sync_playwright() as p:
    root = Path(d) / "site"
    build(root)
    b = p.chromium.launch()
    for w in (375, 1280):
        page = b.new_page(viewport={"width": w, "height": 800})
        page.goto((root / "index.html").as_uri())
        page.screenshot(path=f"atlas-{w}.png")
        for day in SOURCES:
            page.locator("nav a", has_text=day[-2:] + " Dec").click()
            assert page.locator("article").count() == len(
                select(date.fromisoformat(day))
            )
            assert page.evaluate("document.documentElement.scrollWidth") <= w
            heading = page.get_by_role("columnheader", name="Operations")
            assert heading.inner_text() == ("Ops" if w == 375 else "Operations")
            with page.expect_download() as download:
                page.locator("[download]").click()
            assert download.value.suggested_filename == f"{day}.md"
            assert download.value.path().read_text() == brief(date.fromisoformat(day))
            page.locator("td a").first.press("Enter")
            assert page.locator("article:target").count() == 1
        print(w, "passed")
