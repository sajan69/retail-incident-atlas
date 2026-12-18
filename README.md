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

## Evidence export

Run `python atlas.py --json --after 2026-12-04 --through 2026-12-14 --category containment > handover.json` to export the 8 December observation. The `retail-incident-atlas/v1` record includes the publisher, scope, exclusive lower and inclusive upper dates, category and observations. Each summary carries its publication date, service, category, PDF URL and one-based page. Null filters are unrestricted. An empty array means no matches in this collection, not proof that nothing happened.

## Offline dashboard

Run `python dashboard.py report` with a new directory name and open `report/index.html`. Choose a publication cutoff, follow a matrix date to its timeline entry or save the matching Markdown brief. Keep the folder together. Only opening a source PDF needs network access. The snapshots use the same selector and service mapping as the command line.

For browser checks install `playwright==1.66.0` with pip, run `python -m playwright install chromium`, then `python browser_check.py`. This writes two viewport screenshots in the working directory.

## Service impact matrix

Run `python impact.py --through 2026-12-08 > impact.md` for a dated Markdown table. Add `--after 2026-12-04` to isolate the next announcement. Each date links to a PDF page. Read the evidence notes below the table for qualifiers.

The [service mapping](impact.py) expands named shutdowns but keeps group updates separate. One statement can appear in several cells, so counting cells overstates the number of independent reports. Unknown means no matching evidence in the selection, not that a service was unaffected. Later reports do not erase earlier observations.

## Checking citations

Run `python atlas.py > disclosures.md`, `python impact.py > impact.md` and then `lychee --verbose --no-progress --exclude-all-private --max-retries 2 README.md disclosures.md impact.md` with Lychee 0.24.2. CI checks all three documents, including repeated references to the same PDF. A network refusal leaves the link unverified and fails the check. A successful response cannot verify the cited page or the interpretation of its contents.

The [offline citation test](test_sources.py) compares the full Markdown citation counts with the JSON observations and checks that every listed publication is represented.
