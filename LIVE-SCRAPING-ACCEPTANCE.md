# Objective One — verify actual USAU scraping

A working, direct, repeatable scraping pipeline is the first milestone. Do not count preexisting UltiVerse snapshots as direct validation.

## Acceptance

1. An unattended command identifies the Nebraska men's college team (Cornfed) via USAU, including an event-specific source identity/link; reject ambiguous name matches.
2. Discover and retrieve at least its three most recent completed tournaments. For each, preserve source URLs, retrieval timestamps, event dates, teams, seeds, pool and bracket stages, game statuses and opponent-oriented scores. Do not invent placements or missing values.
3. Compare every retrieved Cornfed opponent and final score against the official USAU event/team pages; record expected and actual counts, mismatches and completeness. All three tournaments must pass with zero discrepancies. Prefer independent cross-checks of schedule and tournament pages when both exist.
4. Run twice on separate normal retrievals (no fixture or stale cache counted as a live run). Scheduled games must remain scheduled rather than 0-0 finals; test future games with official available examples or clearly labeled unit fixtures. Handle wrong page identity, missing IDs, access errors and incomplete results without declaring success.
5. Commit the scraper, automated tests and summary verification report (no roster PII or secrets). All tests pass. No automated workarounds for anti-bot or access controls; bounded, cached requests; stop on denial.

Current status: NOT VERIFIED. First-party calendar discovery passed: 51 event/division rows and 47 event links for 2027; actual result retrieval still returned HTTP 503. The historical snapshot importer successfully processed 18 games across three 2026 tournaments, but those snapshots do not satisfy this goal. The prior published 2023 package returned HTTP 503 on a direct USAU request, so the next step is normal, low-volume direct retrieval and offline parser validation. Do not schedule aggressive polling or use rotating proxies.
