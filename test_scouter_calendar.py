import unittest
from scouter_calendar import parse_calendar, CLUB_CALENDAR_URL


HTML = b"""<h4>January 18-24, 2027</h4>
<table class="schedule-table"><tr class="tournament men event">
<td class="date"><span>Date:</span>1/23-24</td>
<td class="division"><span>Division:</span>Men</td>
<td class="event"><span>Event:</span>Example Open</td>
<td class="location"><span>Location:</span>Lincoln, NE</td>
<td class="results"><a href="https://play.usaultimate.org/events/Example/">Full Results</a></td>
</tr><tr class="tournament women event">
<td class="date">1/23-24</td><td class="division">Women</td>
<td class="event">Example Open</td><td class="location">Lincoln, NE</td>
<td class="results"></td></tr></table>"""


class CalendarTests(unittest.TestCase):
    def test_records_and_divisions(self):
        records = parse_calendar(HTML)
        self.assertEqual(len(records), 2)
        self.assertEqual(records[0]["name"], "Example Open")
        self.assertEqual(records[0]["division"], "Men")
        self.assertEqual(records[0]["season"], 2027)
        self.assertEqual(records[0]["location"], "Lincoln, NE")

    def test_missing_link_not_invented(self):
        self.assertIsNone(parse_calendar(HTML)[1]["event_url"])

    def test_external_link_not_followed(self):
        modified = HTML.replace(b"https://play.usaultimate.org/events/Example/", b"https://example.org/events/Example/")
        self.assertIsNone(parse_calendar(modified)[0]["event_url"])

    def test_invalid_page_rejected(self):
        with self.assertRaises(ValueError):
            parse_calendar(b"<html><title>Error</title></html>")

    def test_club_mixed_calendar(self):
        club = (HTML.replace(b"Division:</span>Men", b"Division:</span>Mixed")
                .replace(b'class="results"', b'class="link"')
                .replace(b"https://play.usaultimate.org/events/Example/", b"http://play.usaultimate.org/events/Example/"))
        record = parse_calendar(club, CLUB_CALENDAR_URL)[0]
        self.assertEqual(record["division"], "Mixed")
        self.assertEqual(record["event_url"], "https://play.usaultimate.org/events/Example/")
