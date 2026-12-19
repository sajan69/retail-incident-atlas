"""Synthetic questions about evidence coverage, never actual compromise labels."""

import json
from collections import Counter
from datetime import date

from atlas import select
from impact import matrix

# Fixed review grid includes services that had not yet appeared at each cutoff.
DAYS = ("2026-12-04", "2026-12-08", "2026-12-14", "2026-12-16")
SERVICES = (
    "Customer database",
    "Everyday Rewards",
    "Woolworths AU online",
    "Woolworths NZ online",
    "BIG W online",
    "MILKRUN",
    "Distribution and stores",
    "Group eCommerce",
    "Order fulfilment",
)
# Hand-labelled first publication supporting each access claim in this collection.
FIRST_ACCESS = {"Customer database": "2026-12-04"}


def outcome(expected: bool, predicted: bool) -> str:
    if predicted:
        return "TP" if expected else "FP"
    return "FN" if expected else "TN"


def evaluate() -> dict:
    cases = []
    counts = {method: Counter() for method in ("any_mention", "access_only")}
    for day in DAYS:
        cells = matrix(select(date.fromisoformat(day)))
        for service in SERVICES:
            first = FIRST_ACCESS.get(service)
            expected = first is not None and first <= day
            evidence = cells.get(service, {}).get("access", [])
            predictions = {
                "any_mention": service in cells,
                "access_only": bool(evidence),
            }
            results = {}
            for method, prediction in predictions.items():
                label = outcome(expected, prediction)
                counts[method][label] += 1
                results[method] = label
            cases.append(
                {
                    "through": day,
                    "service": service,
                    "expected": "supported" if expected else "unknown",
                    "access_sources": [
                        f"{row.source_url}#page={row.page}" for row in evidence
                    ],
                    "results": results,
                }
            )
    return {
        "question": "Does this collection support reporting data access for this service?",
        "scope": "Synthetic claims; unknown does not mean unaffected.",
        "counts": {
            method: {key: c[key] for key in ("TP", "FP", "TN", "FN")}
            for method, c in counts.items()
        },
        "cases": cases,
    }


if __name__ == "__main__":
    print(json.dumps(evaluate(), indent=2))
