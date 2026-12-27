"""Two-team live discovery smoke test; not the full score-verification gate."""
from __future__ import annotations

import json
from datetime import datetime, timezone
from urllib.robotparser import RobotFileParser

import requests

from usau_scraper._http import USAUSession, permitted_urls
from usau_scraper.teamScraper import getTeamSchedule


TARGETS = (
    dict(label="Nebraska Cornfed", competition="College", division="Men",
         filters=dict(schoolName="Nebraska", competitionLevel="College",
                      genderDivision="Men")),
    dict(label="Omaha Fatal Attraction", competition="Club", division="Mixed",
         filters=dict(teamName="Fatal Attraction", state="NE", competitionLevel="Club",
                      genderDivision="Mixed")),
)
ROBOTS_URL = "https://play.usaultimate.org/robots.txt"
TEAM_SEARCH_URL = "https://play.usaultimate.org/teams/events/rankings/"


def normalized(value):
    return " ".join(str(value or "").casefold().split())


def matches_identity(target, team):
    if normalized(team.get("competitionLevel")) != normalized(target["competition"]):
        return False
    if normalized(team.get("genderDivision")) != normalized(target["division"]):
        return False
    if target["competition"] == "College":
        return (normalized(team.get("schoolName")) in {"nebraska", "university of nebraska", "university of nebraska-lincoln"}
                and normalized(team.get("teamName")) == "cornfed")
    return (normalized(team.get("teamName")) == "fatal attraction"
            and "omaha" in normalized(team.get("location")))


def validate_targets(fetch_schedule=getTeamSchedule, *, initial_blocker=None):
    """Assess both targets; stop network use if shared transport is unavailable."""
    report = {"retrieved_at": datetime.now(timezone.utc).isoformat(), "teams": [],
              "full_score_verification": False}
    blocker = initial_blocker
    for target in TARGETS:
        result = {"team": target["label"], "competition": target["competition"],
                  "division": target["division"], "query": target["filters"]}
        if blocker:
            result.update(status="blocked", reason=blocker)
        else:
            try:
                response = fetch_schedule(**target["filters"])
                teams = [team for team in response.get("teams", []) if matches_identity(target, team)]
                if len(teams) != 1:
                    result.update(status="identity_not_verified", matches=len(teams))
                else:
                    team = teams[0]
                    tournaments = team.get("tournaments") or {}
                    result.update(status="discovered" if team.get("sourceURL") and tournaments else "incomplete",
                                  source_url=team.get("sourceURL"), tournaments=len(tournaments),
                                  games=sum(len(t.get("games", [])) for t in tournaments.values()))
            except (requests.RequestException, PermissionError) as error:
                # A 503 before filtering is a shared host failure, not a team-name failure.
                status = (error.response.status_code if isinstance(error, requests.HTTPError)
                          and error.response is not None else None)
                result.update(status="blocked", reason=f"HTTP {status}" if status else type(error).__name__)
                if status in (403, 429, 503) or status is None or status >= 500:
                    blocker = "Shared access/transport stopped: " + result["reason"]
            except (ValueError, IndexError, KeyError, AttributeError) as error:
                result.update(status="parser_error", reason=type(error).__name__)
        report["teams"].append(result)
    return report


def live_report():
    # Fail closed if robots cannot be checked; don't route around a denial or retry.
    try:
        with USAUSession() as session:
            response = session.get(ROBOTS_URL)
        parser = RobotFileParser(ROBOTS_URL)
        parser.parse(response.text.splitlines())
        user_agent = requests.utils.default_user_agent()
        allowed = lambda url: parser.can_fetch(user_agent, url)
        if not allowed(TEAM_SEARCH_URL):
            return validate_targets(initial_blocker="Official robots policy excludes team search")
    except requests.RequestException as error:
        status = (error.response.status_code if isinstance(error, requests.HTTPError)
                  and error.response is not None else None)
        return validate_targets(initial_blocker=f"Host preflight HTTP {status}" if status else "Host preflight unavailable")
    with permitted_urls(allowed):
        return validate_targets()


if __name__ == "__main__":
    report = live_report()
    print(json.dumps(report, indent=2))
    raise SystemExit(0 if all(t["status"] == "discovered" for t in report["teams"]) else 1)
