# Retail Incident Atlas

Reconstruct what a retail incident analyst could have reported on a particular date. This independent case study covers four Woolworths Group disclosures from 4–16 December 2026. Each observation links to the original announcement.

With Python 3.12, no runtime packages or network access are required:

```sh
python atlas.py --through 2026-12-08
python atlas.py --category access > access.md
python -m unittest -v
```

The first command returns three observations: database access, a precautionary restriction and a later shutdown. The access report includes only the database disclosure. The database size is not a confirmed victim count.

For a shift handover, run `python atlas.py --after 2026-12-08 --through 2026-12-14`. This excludes the earlier briefing date and returns only the 14 December distribution update. It describes newly published information, not necessarily new events. Equal dates produce an empty report; reversed dates are rejected.

The offline renderer filters manually classified observations by inclusive publication day, not incident time. The collection is selective, not a live service monitor. It contains no private telemetry and cannot establish initial access, attribution or dependencies between systems.

CI runs the example and tests for date boundaries, missing evidence and separation of containment from access. For the same style checks, install Ruff 0.17.7 and run `ruff format --check .` and `ruff check .`.
