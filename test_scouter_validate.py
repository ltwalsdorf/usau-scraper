import unittest
from unittest.mock import Mock, patch

import requests
from bs4 import BeautifulSoup

from scouter_validate import TARGETS, matches_identity, validate_targets, live_report
from usau_scraper._http import USAUSession, permitted_urls
from usau_scraper.teamScraper import fillInBasicInfo


def profile(title, competition, division, city):
    return BeautifulSoup(f'''<div class="profile_info"><h4>{title}</h4></div>
    <dl id="CT_Main_0_ucTeamDetails_dlCompetitionLevel"><dd>{competition}</dd></dl>
    <dl id="CT_Main_0_ucTeamDetails_dlGenderDivision"><dd>{division}</dd></dl>
    <dl id="CT_Main_0_ucTeamDetails_dlCity"><dd>{city}</dd></dl>''', 'html.parser')


class ValidateTests(unittest.TestCase):
    def test_both_real_target_profiles_are_supported(self):
        nebraska = fillInBasicInfo(profile("Nebraska (Cornfed)", "College", "Men", "Lincoln, NE"))
        fatal = fillInBasicInfo(profile("Fatal Attraction", "Club", "Mixed", "Omaha, NE"))
        self.assertTrue(matches_identity(TARGETS[0], nebraska))
        self.assertTrue(matches_identity(TARGETS[1], fatal))
        self.assertFalse(matches_identity(TARGETS[0], fatal))
        self.assertFalse(matches_identity(TARGETS[1], {**fatal, "location": "Chicago, IL"}))

    def test_two_differently_filtered_calls(self):
        fake = Mock(side_effect=[
            {"teams": [{**fillInBasicInfo(profile("Nebraska (Cornfed)", "College", "Men", "Lincoln, NE")),
                        "sourceURL": "https://play.usaultimate.org/teams/example-nebraska/", "tournaments": {"A": {"games": [{}]}}}]},
            {"teams": [{**fillInBasicInfo(profile("Fatal Attraction", "Club", "Mixed", "Omaha, NE")),
                        "sourceURL": "https://play.usaultimate.org/teams/example-omaha/", "tournaments": {"B": {"games": [{}, {}]}}}]}
        ])
        report = validate_targets(fake)
        self.assertEqual([t["status"] for t in report["teams"]], ["discovered", "discovered"])
        self.assertEqual([t["games"] for t in report["teams"]], [1, 2])
        self.assertEqual(fake.call_args_list[0].kwargs, TARGETS[0]["filters"])
        self.assertEqual(fake.call_args_list[1].kwargs, TARGETS[1]["filters"])
        self.assertFalse(report["full_score_verification"])

    def test_shared_503_records_both_blocked_without_repeated_requests(self):
        response = requests.Response()
        response.status_code = 503
        fake = Mock(side_effect=requests.HTTPError(response=response))
        report = validate_targets(fake)
        self.assertEqual(fake.call_count, 1)
        self.assertEqual([t["status"] for t in report["teams"]], ["blocked", "blocked"])

    @patch('requests.Session.request')
    def test_preflight_503_blocks_both_names(self, request):
        response = requests.Response()
        response.status_code = 503
        request.return_value = response
        report = live_report()
        self.assertEqual(request.call_count, 1)
        self.assertTrue(all(t['reason'] == 'Host preflight HTTP 503' for t in report['teams']))

    @patch('requests.Session.request')
    def test_disallowed_team_search_blocks_both(self, request):
        response = requests.Response()
        response.status_code = 200
        response._content = b'User-agent: *\nDisallow: /teams/events/'
        request.return_value = response
        report = live_report()
        self.assertEqual(request.call_count, 1)
        self.assertTrue(all('robots policy' in t['reason'] for t in report['teams']))

    @patch('requests.Session.request')
    def test_robots_url_policy_prevents_retrieval(self, request):
        with permitted_urls(lambda url: False):
            with self.assertRaises(PermissionError):
                USAUSession().get('https://play.usaultimate.org/teams/example/')
        request.assert_not_called()
