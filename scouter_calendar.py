"""Bounded read-only USA Ultimate college calendar discovery."""
from __future__ import annotations

import argparse
import json
import re
from datetime import datetime, timezone
from urllib.parse import urljoin, urlparse

import requests
from bs4 import BeautifulSoup

CALENDAR_URL = "https://usaultimate.org/college/schedule/"
MAX_HTML_BYTES = 4_000_000


def _is_event_url(url: str) -> bool:
    p = urlparse(url)
    return (p.scheme == "https" and p.hostname == "play.usaultimate.org"
            and p.port in (None, 443) and not p.username and not p.password
            and p.path.startswith("/events/") and p.path != "/events/")


def _cell_text(row, cls):
    cell = row.select_one("td." + cls)
    if cell is None:
        return ""
    return " ".join(str(s).strip() for s in cell.stripped_strings
                    if str(s).strip().casefold() != (cls + ":").casefold())


def parse_calendar(html: bytes) -> list[dict]:
    soup = BeautifulSoup(html, "html.parser")
    rows = soup.select("table.schedule-table tr.tournament")
    if not rows:
        raise ValueError("No tournament rows: wrong page or calendar format changed")
    records = []
    for row in rows:
        event = _cell_text(row, "event")
        division = _cell_text(row, "division")
        if not event or not division:
            raise ValueError("Tournament row missing event or division")
        heading = row.find_previous("h4")
        year = None
        if heading:
            matches = re.findall(r"\b(20\d{2})\b", heading.get_text(" ", strip=True))
            if len(set(matches)) == 1:
                year = int(matches[0])
        link = row.select_one("td.results a[href]")
        url = urljoin(CALENDAR_URL, link["href"]) if link else None
        if url and not _is_event_url(url):
            url = None
        records.append({
            "name": event, "division": division,
            "date_label": _cell_text(row, "date"),
            "season": year, "location": _cell_text(row, "location"),
            "event_url": url,
        })
    return records


def fetch_calendar() -> dict:
    # No retries, proxy rotation, authentication or browser impersonation.
    with requests.Session() as session:
        with session.get(CALENDAR_URL, timeout=(8, 20), stream=True,
                         allow_redirects=False) as response:
            response.raise_for_status()
            if response.status_code != 200:
                raise ValueError(f"Unexpected HTTP status {response.status_code}")
            if "html" not in response.headers.get("Content-Type", "").lower():
                raise ValueError("Expected HTML response")
            content = bytearray()
            for chunk in response.iter_content(chunk_size=64 * 1024):
                content.extend(chunk)
                if len(content) > MAX_HTML_BYTES:
                    raise ValueError("Calendar response exceeded size limit")
    events = parse_calendar(bytes(content))
    return {
        "source_url": CALENDAR_URL,
        "retrieved_at": datetime.now(timezone.utc).isoformat(),
        "events": events,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--summary", action="store_true",
                        help="Print aggregate discovery counts instead of event records")
    args = parser.parse_args()
    result = fetch_calendar()
    if args.summary:
        records = result.pop("events")
        result["event_division_rows"] = len(records)
        result["rows_with_official_event_url"] = sum(bool(r["event_url"]) for r in records)
        result["season_years"] = sorted({r["season"] for r in records if r["season"]})
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
