# Initial data-source feasibility (2026-12-27)

- The public [ultidb/source-data](https://github.com/ultidb/source-data) repository publishes schema-versioned JSON snapshots. It has no license shown in its repository metadata, so this project has not copied its implementation or bundled its data.
- Direct unauthenticated request to UltiVerse's team-search endpoint returned HTTP 403 with error code 1010 from the cloud runtime. No live API integration is established; no access controls were bypassed.
- The public live-branch GitHub directory contained 449 USAU 2026 tournament snapshots. Three independently inspected documents included Nebraska (Cornfed):
  - Midwest Throwdown: 24 teams, 7 Cornfed game records.
  - Western North Central D-I conferences: 7 teams, 5 Cornfed game records.
  - North Central D-I regionals: 12 teams, 6 Cornfed game records.
- All 18 identified game records were marked Final. These are historical snapshots dated August 28; not proof of live retrieval or of complete historical coverage. USAU pages could not be independently checked during this pass.
- Each Nebraska team object was missing sourceTeamId and URL, despite the schema carrying those fields. Never merge identities across events on a name alone. Placements and future opponent logic require further verification.
- `snapshot_import.py` is an independently written, local-file-only importer for authorized snapshots. It emits team-oriented game records, preserves source provenance and excludes roster details. It does not use the live backend or store upstream data in this repository.

Run:

```
python -m unittest discover -v
python snapshot_import.py /path/to/authorized-snapshot.json --team Nebraska
```

Next: establish a permitted, reliable live or recurring data source, verify results directly against USAU, and resolve stable team identity before building the website. No polling is enabled.

## Alternative: Apache-licensed usau-scraper

Tested the published `usau-scraper 0.2.0` package in an isolated Python 3.12 environment on December 27. Installation succeeded, including dependencies. The release exports team functions, but its tournament-pool function is an empty stub, even though the later GitHub main branch implements tournament pool and bracket parsing. A bounded invocation of the published team-schedule function for Nebraska/Cornfed returned HTTP 503 from USAU's team rankings page before it could retrieve a team. No data was recovered and no request was retried or routed around the failure. The 503 does not prove the parser is incompatible; the live retrieval is simply unverified. The package currently performs worse than the three retrievable historical snapshots, but could be retested if normal USAU access becomes available. No dependency was adopted.

## Direct college schedule verified (December 27)

Two normal read-only GETs to https://usaultimate.org/college/schedule/ returned HTTP 200 and the actual college schedule markup. The new `scouter_calendar.py --summary` entry point returned 51 event/division rows, 47 official event URLs, and season 2027 at 17:23:53 UTC. Four fixture tests cover separate divisions, missing or external links, and unexpected pages. This confirms first-party calendar discovery, not team membership or tournament scores.

The official 2026 Midwest Throwdown event schedule at play.usaultimate.org separately returned HTTP 503 (upstream connection reset). We did not change IPs, spoof browser characteristics, retry the denied page, or claim a working results source. The fork's bounded USAUSession now raises HTTP errors, rejects unexpected redirects and non-USAU destinations, and uses timeouts; tournament URI handling and pandas HTML parsing were repaired. Four additional transport/URI tests pass alongside the seven snapshot tests and four calendar tests (15 total). The new scraper remains unable to validate the three Cornfed tournaments directly until USAU event pages are accessible normally.

## Two-team validation and transport diagnosis (December 27)

The user requested Nebraska (Cornfed), college men, and Omaha Fatal Attraction, club mixed, for every validation run. Both are explicit targets in `scouter_validate.py`. The earlier team search failed on its unfiltered first GET, before the code submitted any team name. At approximately 20:48 UTC an independent standard-library HTTP GET to the results host's robots.txt returned HTTP 503 with an upstream connection reset; the official public club calendar host returned HTTP 200. No additional results-host requests were made in that diagnostic pass. A different team name cannot change that host-level failure.

Direct club calendar retrieval initially produced 220 rows but zero links; the parser assumed the college calendar's `td.results` cell while club uses `td.link` and sometimes publishes HTTP URLs. Fixed both, upgrading only the official results host to HTTPS. A live run at 20:49:20 UTC confirmed 220 rows and 217 official event links for 2026. Club profile parsing now supports plain club names without school/nickname parentheses, and team schedule records retain the source URL. Both team identities, shared preflight failure, explicit robots exclusions, and club link parsing are covered in the expanded 22 passing tests. No actual opponent-score validation has been completed for either team; see LIVE-SCRAPING-ACCEPTANCE.md.
