"""Build a dated Markdown brief from curated public disclosures."""

import argparse
import json
from dataclasses import asdict, dataclass
from datetime import date

SOURCES = {
    "2026-12-04": "https://www.woolworthsgroup.com.au/content/dam/wwg/investors/asx-announcements/2026/3163316.pdf",
    "2026-12-08": "https://announcements.asx.com.au/asxpdf/20261208/pdf/077ly3k78h6261.pdf",
    "2026-12-14": "https://announcements.asx.com.au/asxpdf/20261214/pdf/077t1md67r9rgq.pdf",
    "2026-12-16": "https://www.woolworthsgroup.com.au/content/dam/wwg/investors/asx-announcements/2026/16-december-asx-announcement.pdf",
}

OBSERVATIONS = [
    (
        "2026-12-04",
        "access",
        "Customer database",
        "Woolworths reported unauthorised access to customer data. About 14 million Australian records were in the database; the affected population was still being assessed.",
    ),
    (
        "2026-12-04",
        "containment",
        "Everyday Rewards",
        "Access to the website and app was restricted as a precaution.",
    ),
    (
        "2026-12-08",
        "containment",
        "Online shopping and rewards",
        "The group reported possible activity on additional systems and isolated systems. Temporary shutdowns covered Woolworths Australia and New Zealand, BIG W and MILKRUN.",
    ),
    (
        "2026-12-14",
        "operations",
        "Distribution",
        "Distribution and store operations were disrupted. Stores continued trading while eCommerce remained closed.",
    ),
    (
        "2026-12-16",
        "operations",
        "Fulfilment",
        "The CEO described cancelled orders and gaps on shelves following disruption to picking, transport and restocking.",
    ),
]


@dataclass(frozen=True)
class Evidence:
    published: str
    category: str
    service: str
    summary: str
    source_url: str
    page: int = 2


def select(
    as_of: date, category: str | None = None, *, after: date | None = None
) -> list[Evidence]:
    if after and after > as_of:
        raise ValueError("--after cannot be later than --through")
    rows = []
    for day, kind, service, claim in OBSERVATIONS:
        published = date.fromisoformat(day)
        if published > as_of or (after and published <= after):
            continue
        if category and kind != category:
            continue
        rows.append(Evidence(day, kind, service, claim, SOURCES[day]))
    return rows


def brief(
    as_of: date,
    category: str | None = None,
    *,
    after: date | None = None,
    as_json: bool = False,
) -> str:
    rows = select(as_of, category, after=after)
    scope = "Selected public statements by publication date. A service interruption alone does not establish data access or an attack path."
    if as_json:
        return json.dumps(
            {
                "schema": "retail-incident-atlas/v1",
                "publisher": "Woolworths Group",
                "scope": scope,
                "after": after.isoformat() if after else None,
                "through": as_of.isoformat(),
                "category": category,
                "observations": [asdict(row) for row in rows],
            },
            indent=2,
            ensure_ascii=False,
        )
    window = f"after {after} through {as_of}" if after else f"through {as_of}"
    lines = [
        f"# Woolworths Group | Disclosures {window}",
        "",
        scope,
        "",
    ]
    for row in rows:
        lines.extend(
            [
                f"## {row.published} · {row.service} ({row.category})",
                "",
                row.summary,
                "",
                f"[Group disclosure, page {row.page}]({row.source_url}#page={row.page})",
                "",
            ]
        )
    if not rows:
        lines.append("No matching disclosures in this collection.")
    return "\n".join(lines)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--through", type=date.fromisoformat, default=date.fromisoformat(max(SOURCES))
    )
    parser.add_argument("--category", choices=sorted({row[1] for row in OBSERVATIONS}))
    parser.add_argument(
        "--after",
        type=date.fromisoformat,
        help="Exclude disclosures on or before this date",
    )
    parser.add_argument(
        "--json", action="store_true", help="Emit a versioned evidence record"
    )
    args = parser.parse_args()
    try:
        print(brief(args.through, args.category, after=args.after, as_json=args.json))
    except ValueError as error:
        parser.error(str(error))
