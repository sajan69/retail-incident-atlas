"""Generate a linked set of self-contained disclosure snapshots."""

import argparse
from base64 import b64encode
from datetime import date
from html import escape
from pathlib import Path

from atlas import SOURCES, brief, select
from impact import COLUMNS, matrix


def filename(day: str) -> str:
    return "index.html" if day == max(SOURCES) else f"{day}.html"


def snapshot(day: str) -> str:
    cutoff = date.fromisoformat(day)
    rows = select(cutoff)
    # Local files may have distinct origins. Keep the download in this page.
    payload = b64encode(brief(cutoff).encode("utf-8")).decode("ascii")
    links = []
    for cutoff in sorted(SOURCES):
        current = ' aria-current="page"' if cutoff == day else ""
        links.append(f'<a href="{filename(cutoff)}"{current}>{cutoff[-2:]} Dec</a>')
    notes = []
    for i, row in enumerate(rows):
        notes.append(f"""<article id="note-{i}" tabindex="-1">
        <small>{row.published[-2:]} DEC / {escape(row.category.upper())}</small>
        <h3>{escape(row.service)}</h3><p>{escape(row.summary)}</p>
        <a href="{escape(row.source_url)}#page={row.page}">Source PDF · p. {row.page}</a></article>""")
    table = []
    for service, cells in matrix(rows).items():
        values = []
        for category in COLUMNS:
            refs = [
                f'<a href="#note-{rows.index(r)}">{r.published[-2:]} Dec</a>'
                for r in cells[category]
            ]
            values.append("<td>" + (" ".join(refs) or "—") + "</td>")
        table.append(
            f'<tr><th scope="row">{escape(service)}</th>{"".join(values)}</tr>'
        )
    css = Path(__file__).with_name("atlas.css").read_text(encoding="utf-8")
    return f"""<!doctype html><html lang="en"><meta charset="utf-8">
    <meta name="viewport" content="width=device-width,initial-scale=1">
    <title>Retail Incident Atlas | Through {day}</title><style>{css}</style>
    <header><small>RETAIL INCIDENT ATLAS　/　DEC 2026</small>
    <h1>Woolworths Group</h1>Independent review of public disclosures</header>
    <nav aria-label="Published through"><strong>Published through</strong>{"".join(links)}
    <a download="{day}.md" href="data:text/markdown;charset=utf-8;base64,{payload}">Save brief ↓</a></nav>
    <main><section><h2>Service impact</h2>
    <p>Select a date in the table to read the evidence. A shutdown alone does not establish data access.</p>
    <table><caption>— Unknown in this selection · Historical reports only</caption>
    <thead><tr><th>Service</th><th>Data access</th><th>Containment</th><th aria-label="Operations"><span>Operations</span><abbr title="Operations">Ops</abbr></th></tr></thead>
    <tbody>{"".join(table)}</tbody></table></section>
    <section><h2>Disclosure timeline</h2>{"".join(notes)}</section></main></html>"""


def build(directory: Path) -> None:
    directory.mkdir()
    for day in sorted(SOURCES):
        (directory / filename(day)).write_text(snapshot(day), encoding="utf-8")
        (directory / f"{day}.md").write_text(
            brief(date.fromisoformat(day)), encoding="utf-8"
        )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path, help="New output directory")
    try:
        build(parser.parse_args().directory)
    except OSError as error:
        parser.error(str(error))
