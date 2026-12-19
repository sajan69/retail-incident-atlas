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

## Analyst brief · 16 December 2026

The strongest evidence for data access in these four announcements concerns the customer database. The wider list of brands describes service interruptions. It is not a list of confirmed data breaches.

| Publication                                                                                                                           | What changed in the briefing                                                                                                        | Limit on interpretation                                                                              |
| ------------------------------------------------------------------------------------------------------------------------------------- | ----------------------------------------------------------------------------------------------------------------------------------- | ---------------------------------------------------------------------------------------------------- |
| [4 Dec](https://www.woolworthsgroup.com.au/content/dam/wwg/investors/asx-announcements/2026/3163316.pdf#page=2)                       | Woolworths reported unauthorised access to customer data and restricted access to Everyday Rewards.                                 | About 14 million Australian records describes the database, not a verified count of affected people. |
| [8 Dec](https://announcements.asx.com.au/asxpdf/20261208/pdf/077ly3k78h6261.pdf#page=2)                                               | The group described temporary online shopping and rewards shutdowns across Woolworths Australia and New Zealand, BIG W and MILKRUN. | Isolation is a response action. It does not establish access to each service's data.                 |
| [14 Dec](https://announcements.asx.com.au/asxpdf/20261214/pdf/077t1md67r9rgq.pdf#page=2)                                              | Distribution and store operations were disrupted while stores continued trading and eCommerce remained closed.                      | A store can be open while supply is disrupted.                                                       |
| [16 Dec](https://www.woolworthsgroup.com.au/content/dam/wwg/investors/asx-announcements/2026/16-december-asx-announcement.pdf#page=2) | The CEO described cancelled orders and missing stock on shelves.                                                                    | These customer impacts do not identify the initial entry point or the actor.                         |

**Example handover:** A reader asking about BIG W on 8 December can report the online shutdown. To report customer data access specifically at BIG W, the reader would need separate evidence linking that service to the accessed data. Leave the access cell unknown.

This is a historical reconstruction. The dates are publication dates, not incident start times. The [selector](atlas.py) filters manually summarised statements before the matrix expands their service scope. The [dashboard](dashboard.py) renders that same selection with local navigation and embedded downloads. It does not fetch updates, inspect systems or verify the publisher's account independently.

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

## Synthetic briefing exercise

Run `python tabletop.py > cases.json` to inspect every decision and supporting access citation. The [exercise](tabletop.py) asks whether a dated brief supports a data access claim for each of nine services at four cutoffs. The fixed grid includes services before their first mention. The hand-labelled reference treats only the customer database as supported from 4 December onward. All other cases are unknown.

Python 3.12.16, 36 synthetic questions on the same five curated observations:

| Rule                                | Supported correctly | Unsupported claim | Correctly withheld | Missed support |
| ----------------------------------- | ------------------: | ----------------: | -----------------: | -------------: |
| Treat any service mention as access |                   4 |                21 |                 11 |              0 |
| Require an access observation       |                   4 |                 0 |                 32 |              0 |

For example, the 8 December BIG W online shutdown supports a containment entry. Calling that entry data access would overstate the evidence. The baseline deliberately makes this mistake. The four positives repeat one disclosure; these are dependent checks of a manually tagged collection, not an estimate of breach detection accuracy. An incorrect tag can still spread to several services. A separate fault injection test demonstrates this failure without modifying the case study.
