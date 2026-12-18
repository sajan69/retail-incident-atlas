"""Compare reported impacts by service and publication window."""

import argparse
from datetime import date

from atlas import SOURCES, Evidence, select

COLUMNS = ("access", "containment", "operations")
# A group-wide update does not establish an effect at every subsidiary.
SCOPES = {
    "Customer database": ("Customer database",),
    "Everyday Rewards": ("Everyday Rewards",),
    "Online shopping and rewards": (
        "Everyday Rewards",
        "Woolworths AU online",
        "Woolworths NZ online",
        "BIG W online",
        "MILKRUN",
    ),
    "Distribution": ("Distribution and stores", "Group eCommerce"),
    "Fulfilment": ("Order fulfilment", "Distribution and stores"),
}


def matrix(rows: list[Evidence]) -> dict[str, dict[str, list[Evidence]]]:
    result = {}
    for row in rows:
        for service in SCOPES[row.service]:
            cells = result.setdefault(service, {key: [] for key in COLUMNS})
            cells[row.category].append(row)
    return result


def render(through: date, after: date | None = None) -> str:
    rows = select(through, after=after)
    period = f"after {after} through {through}" if after else f"through {through}"
    lines = [
        f"# Woolworths Group | Impact evidence {period}",
        "",
        "Dates link to disclosures. Unknown means no matching observation in this window. "
        "These are historical reports, not current service states or proof of compromise.",
        "",
    ]
    if not rows:
        return "\n".join([*lines, "No matching disclosures in this collection."])
    lines.extend(
        [
            "| Service | Data access | Containment | Operations |",
            "| --- | --- | --- | --- |",
        ]
    )
    for service, cells in matrix(rows).items():
        entries = []
        for key in COLUMNS:
            links = [
                f"[{r.published}]({r.source_url}#page={r.page})" for r in cells[key]
            ]
            entries.append(", ".join(links) or "Unknown")
        lines.append(f"| {service} | " + " | ".join(entries) + " |")
    lines.extend(["", "## Evidence notes", ""])
    lines.extend(f"- {r.published} · {r.service}: {r.summary}" for r in rows)
    return "\n".join(lines)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--through", type=date.fromisoformat, default=date.fromisoformat(max(SOURCES))
    )
    parser.add_argument("--after", type=date.fromisoformat)
    args = parser.parse_args()
    try:
        print(render(args.through, args.after))
    except ValueError as error:
        parser.error(str(error))
