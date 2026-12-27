import unittest
from unittest.mock import patch
import requests

from usau_scraper._http import USAUSession
from usau_scraper.tournamentScraper import queryTournament


class TransportTests(unittest.TestCase):
    @patch("requests.Session.request")
    def test_503_not_parsed(self, original):
        response = requests.Response()
        response.status_code = 503
        original.return_value = response
        with self.assertRaises(requests.HTTPError):
            with USAUSession() as session:
                session.get("https://play.usaultimate.org/events/example/")
        self.assertEqual(original.call_count, 1)
        self.assertEqual(original.call_args.kwargs["timeout"], (8, 20))
        self.assertFalse(original.call_args.kwargs["allow_redirects"])

    @patch("requests.Session.request")
    def test_unexpected_redirect_stops(self, original):
        response = requests.Response()
        response.status_code = 302
        original.return_value = response
        with self.assertRaises(requests.HTTPError):
            USAUSession().get("https://play.usaultimate.org/events/example/")

    @patch("requests.Session.request")
    def test_wrong_host_rejected_without_request(self, original):
        with self.assertRaises(ValueError):
            USAUSession().get("https://example.invalid/events/x")
        original.assert_not_called()

    def test_direct_tournament_url(self):
        name, url = queryTournament("College", "Men", {
            "tournamentURI": "https://play.usaultimate.org/events/Example/schedule/Men/CollegeMen/",
            "eventName": "Example Tournament"})
        self.assertEqual(name, "Example Tournament")
        self.assertEqual(url, "https://play.usaultimate.org/events/Example")
