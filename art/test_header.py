import unittest
from datetime import date, timedelta

from header import activity, label, render


def profile(*counts):
    days = [
        {"date": (date(2026, 1, 1) + timedelta(i)).isoformat(), "contributionCount": n} for i, n in enumerate(counts)
    ]
    weeks = [{"contributionDays": days[:4]}, {"contributionDays": days[4:]}]
    return {
        "repositories": {"totalCount": 217},
        "contributionsCollection": {"contributionCalendar": {"weeks": weeks}},
    }


class ProfileTests(unittest.TestCase):
    def test_rolling_week_and_longer_streak(self):
        self.assertEqual(activity(profile(9, 1, 1, 2, 1, 3, 4, 5)), (217, [1, 1, 2, 1, 3, 4, 5], 8))

    def test_unfinished_day(self):
        self.assertEqual(activity(profile(0, 0, 0, 0, 0, 1, 0))[-1], 1)
        self.assertEqual(activity(profile(0, 0, 0, 0, 1, 0, 0))[-1], 0)
        self.assertEqual(label(1, "day"), "1 day")

    def test_partial_calendar(self):
        with self.assertRaises(ValueError):
            activity(profile(1, 0, 2))

    def test_activity_strips(self):
        for phone in (False, True):
            svg = render(phone, 217, [0, 0, 0, 0, 0, 0, 1], 1)
            self.assertIn("1 contribution over seven days, 1 day in a row", svg)
            self.assertEqual(svg.count('width="14"'), 7)
            self.assertNotIn("data:image", svg)
