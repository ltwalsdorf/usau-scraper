# Objective One — verify actual USAU scraping

A working, direct, repeatable scraping pipeline is the first milestone. Both teams must be included on every validation run. Do not count preexisting snapshots or third-party rankings as direct validation.

## Required validation teams

| Team | Competition | Division | Identity criteria |
| --- | --- | --- | --- |
| Nebraska (Cornfed) | College | Men's | Nebraska university, Cornfed nickname, official team identity |
| Fatal Attraction | Club | Mixed | Fatal Attraction, Omaha, Nebraska, official team identity |

## Acceptance

1. An unattended command identifies both teams via USAU, including an event-specific source identity/link; reject ambiguous names, matching the competition and division as well.
2. For each team, discover and retrieve its three most recent completed tournaments. Do not hardcode the cohort. Preserve source URLs, retrieval timestamps, event dates, teams, seeds, pool and bracket stages, game statuses and opponent-oriented scores. Do not invent placements or missing values.
3. Compare every retrieved opponent and final score against official USAU event/team pages. Record expected and actual counts, mismatches and completeness separately for each team and event. All six tournaments must pass with zero discrepancies. Prefer independent cross-checks of schedule and tournament pages when both exist.
4. Run twice on independent live retrievals. Scheduled games must remain scheduled rather than 0-0 finals; test future games with official available examples or clearly labeled unit fixtures. Handle wrong page identity, missing IDs, access errors and incomplete results without declaring success.
5. Commit scraper, automated tests and a summary report (no roster PII or secrets). All tests pass. Use bounded ordinary retrieval, respect site access rules, and stop on denial. A shared transport failure must report both targets as blocked rather than silently omitting either or repeatedly requesting the same failing host.

### Candidate cohorts (secondary reference only)
As of Dec 27, 2026, [Nebraska's results](https://projectedrankings.ultiworld.com/usau/college/men/XcwPma2BUkS55ObfOw%2BrU6fX4OnPF3KoFfncbv5LRC0%3D) suggest North Central D-I Regionals (6 games), Western North Central D-I Conferences (5), and Old Capitol Open (6), 17 provisional games. [Fatal Attraction's results](https://new.projectedrankings.ultiworld.com/usau/club/mixed/X8Nms2GsdDYMQSOpSjFaA9AoJd6YM62Q7BeAB7BfftM%3D) suggest North Central Mixed Regionals (6), West Plains Mixed Sectionals (6), and Cooler Classic 37 Mixed (6), 18 provisional games. These aid discovery, not acceptance. Include any newer completed tournament discovered by official sources.

### Current status — NOT VERIFIED
First-party calendar discovery passed for college (51 rows, 47 event links) and club (220 rows, 217 event links). Team/results host retrieval remains blocked: an independent, ordinary request without any team name or scraper code to `https://play.usaultimate.org/robots.txt` returned HTTP 503, upstream connection reset. The earlier team search failed on its initial unfiltered GET, before submitting the name. This does not rule out additional parser bugs, but changing the team name cannot fix that failure.

`python scouter_validate.py` is a two-team discovery smoke test with a shared-host preflight, identity checks, and independent results for both targets. It explicitly does not claim full score verification. All 22 local fixture/transport tests pass. The full acceptance gate still requires actual source access and both teams' complete results.

### Scheduled rechecks — December 28–30, 2026

One ordinary request to the results host's `robots.txt` per day on December 28, 29, and 30 returned HTTP 503 (upstream connection reset). On December 30 the final request was at 15:29:31 UTC. Both Nebraska (Cornfed) and Fatal Attraction were blocked before team lookup, with zero of six required tournaments verified against live results. No additional results-host requests were made on those runs. The 22 previously passing fixture/transport tests and verified calendar discovery remain valid, but do not establish live score retrieval. Scheduled retries have ended; the milestone remains incomplete pending normal first-party results-host access. The next live run must still satisfy all acceptance criteria for both teams, including two independent retrievals.
