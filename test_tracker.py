"""Extra examples. Each docstring explains the case that could go wrong."""

import io
import unittest
from contextlib import redirect_stdout
from datetime import date
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

import app
from tracker import clean_log, daily_streaks, freeze_streaks, report, weekly_streaks


def read_dates(*dates):
    return [(day, "read") for day in dates]


class TrackerTests(unittest.TestCase):
    def test_leap_day(self):
        """February 29 connects two months in a leap year."""
        log = read_dates("2024-03-01", "2024-02-28", "2024-02-29")
        self.assertEqual(daily_streaks(log, "read", "2024-03-01"), (3, 3))

    def test_duplicate_undo(self):
        """Removing one copy must leave the other check-in intact."""
        lines = ["1/1/2024, read", "2024-01-01, read", "undo,read"]
        result = clean_log(lines, {"read": "daily"}, "2024-01-01")
        self.assertEqual(result, (read_dates("2024-01-01"), []))

    def test_double_freeze(self):
        """January 31 and February 1 can both freeze without adding days."""
        log = read_dates("2024-01-30", "2024-02-02")
        self.assertEqual(freeze_streaks(log, "read", "2024-02-02"), (2, 2))

    def test_idle_freeze(self):
        """An inactive streak still spends February's freeze on the first."""
        log = read_dates("2024-01-02", "2024-02-02", "2024-02-04")
        self.assertEqual(freeze_streaks(log, "read", "2024-02-04"), (1, 1))

    def test_open_sunday(self):
        """Even on Sunday the current week has time left."""
        log = read_dates("2024-01-01", "2024-01-02", "2024-01-09")
        self.assertEqual(weekly_streaks(log, "read", 2, "2024-01-14"), (1, 1))

    def test_excess_undos(self):
        """Repeated undo cannot remove another habit's history."""
        lines = ["1/1/2024, gym", "1/2/2024, read", "undo,read", "undo,read"]
        result = clean_log(lines, {"read": "daily", "gym": 3}, "2024-01-02")
        self.assertEqual(result, ([("2024-01-01", "gym")], [4]))

    def test_invalid_dates(self):
        """Reject non-leap dates and unsupported ISO shortcuts, then recover."""
        lines = ["2/29/2023,read", "20230301,read", "3/1/2023,read"]
        result = clean_log(lines, {"read": "daily"}, "2023-03-01")
        self.assertEqual(result, (read_dates("2023-03-01"), [1, 2]))

    def test_empty_report(self):
        """A brand-new tracker should show every goal in alphabetical order."""
        rows = report([], {"read": "daily", "gym": 3}, "2024-01-01")
        self.assertEqual(rows, [("gym", 0, 0, 0, "weeks"), ("read", 0, 0, 0, "days")])

    def test_named_goal(self):
        """A mixed-case goal must still match both a check-in and an undo."""
        lines = ["1/3/2024, READ More", "1/1/2024, read more", "undo, Read More"]
        goals = {"Read More": "daily"}
        self.assertEqual(clean_log(lines, goals, "2024-01-03"),
                         ([("2024-01-03", "Read More")], []))
        self.assertEqual(report(lines, goals, "2024-01-03"),
                         [("Read More", 1, 1, 1, "days")])

    def test_missing_text(self):
        """A missing entry cannot discard later valid lines or shift their numbers."""
        lines = [None, "1/1/2024,read", "", "1/3/2024,read"]
        result = clean_log(lines, {"read": "daily"}, "2024-01-03")
        self.assertEqual(result, (read_dates("2024-01-01", "2024-01-03"), [1, 3]))

    def test_restart(self):
        """Reloading must preserve both a custom goal and typed order."""
        with TemporaryDirectory() as folder:
            path = Path(folder) / "progress.json"
            goals = {"run": 2}
            lines = ["1/2/2024,run", "1/1/2024,run", "undo,run"]
            app.save(goals, lines, path)
            self.assertEqual(app.load(path), (goals, lines))

    def test_calendar(self):
        """Calendar labels should distinguish frozen, missed and open days."""
        output = io.StringIO()
        with redirect_stdout(output):
            app.month_view(["2/26/2024,read"], {"read": "daily"}, "read",
                           "2024-02-29", date(2024, 2, 1))
        self.assertIn("26+  27F  28-  29?", output.getvalue())

    def test_milestone(self):
        """A second click on day three should not trigger another award."""
        lines = ["1/1/2024,read", "1/2/2024,read"]
        output = io.StringIO()
        with patch("builtins.input", return_value=""), redirect_stdout(output):
            for _ in range(2):
                app.update(lines, {"read": "daily"}, "2024-01-03", "read", False)
        self.assertEqual(output.getvalue().count("Milestone"), 1)
        self.assertEqual(len(lines), 3)
