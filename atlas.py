"""Build a dated Markdown brief from curated public disclosures."""

import argparse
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


def brief(
    as_of: date, category: str | None = None, *, after: date | None = None
) -> str:
    if after and after > as_of:
        raise ValueError("--after cannot be later than --through")
    window = f"after {after} through {as_of}" if after else f"through {as_of}"
    lines = [
        f"# Woolworths Group | Disclosures {window}",
        "",
        "Selected public statements by publication date. A service interruption alone does not establish data access or an attack path.",
        "",
    ]
    for day, kind, service, claim in OBSERVATIONS:
        published = date.fromisoformat(day)
        if published > as_of or (after and published <= after):
            continue
        if category and kind != category:
            continue
        lines.extend(
            [
                f"## {day} · {service} ({kind})",
                "",
                claim,
                "",
                f"[Group disclosure, page 2]({SOURCES[day]}#page=2)",
                "",
            ]
        )
    if len(lines) == 4:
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
    args = parser.parse_args()
    try:
        print(brief(args.through, args.category, after=args.after))
    except ValueError as error:
        parser.error(str(error))
