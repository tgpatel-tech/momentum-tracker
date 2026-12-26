# Momentum

A Python terminal tracker for New Year's resolutions. Compare daily streaks,
see which dates used a freeze, and track weekly goals from Monday to Sunday.

## Try it in 30 seconds

Run `python app.py --demo` with Python 3.9 or newer. The demo uses sample
data and never opens your personal log. No extra packages are required.

```text
READ  /  daily  /  Days done 3
  This week  [#......] 1/7   Open today
  Streak in days   Current 3   Best 3

READ   /   January 2027
  Mo   Tu   We   Th   Fr   Sa   Su
                      1+   2+   3F
  4+   5?   6.   7.   8.   9.  10.
```

Reading twice on January 2 counts as one day. Missing January 3 uses the
month's freeze. Reading again on January 4 brings the streak to three.
The calendar uses `+` for completed days, `F` for a freeze, `-` for a miss,
`?` for today if still open, and `.` for future dates.

## Track your own goals

Run **`python app.py`**. The app starts with reading, gym and coding goals
and an empty log. The menu uses your computer's local date.

| Menu | What to do |
| --- | --- |
| 1. Check in | Pick a resolution by name. Press Enter for today or enter a past date. |
| 2. Progress | Compare current and best streaks and see your weekly progress. |
| 3. Calendar | Enter a month like `2027-01`, or press Enter for this month. |
| 4. Undo | Remove the last entry you typed for the chosen resolution. |
| 5. Add goal | Enter a name and choose `daily` or a target of 1–7 days per week. |
| 6. Save and exit | Close the app. Changes are also saved after each edit. |

A daily goal has one freeze per month. Weekly goals count successful weeks
and have no freezes, even if the target is seven. Milestones celebrate streaks
of 3, 7, 14 and 30 days or weeks.

After four full weeks, the coach suggests a target you reached in at least
three of them. If two or more weeks were empty, it suggests starting with one
day per week. It never changes your goals.

The app saves beside the program in `progress.json`, which Git ignores.
Keep this file private and run one copy of the app at a time. If it won't
load, back it up and check its contents before restarting. The app prevents
duplicate check-ins. The log parser preserves repeats so undo works on one
entry at a time.

## Assessment and tests

| Command | Purpose |
| --- | --- |
| `python tracker.py` | Print the report for the starter's messy log. |
| `python check.py` | Run the official checker for all five levels. |
| `python -m unittest -v` | Run 18 extra tests with descriptions of each case. |

The submission file is [tracker.py](tracker.py). All interactive features
are in [app.py](app.py). See the [function walkthrough](WALKTHROUGH.md),
[original assessment](ASSESSMENT.md) and [Code2College starter](https://github.com/Code2College-Content/resolution-tracker-starter).
