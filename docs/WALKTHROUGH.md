# How Momentum counts a streak

Open [tracker.py](../tracker.py) beside this guide. Try predicting each result
before you run it. Use `python app.py --demo` to see the example without
changing your own log.

## Follow one habit through the functions

Imagine reading on January 1, 2, 2 and 4, 2027. Today is January 5.

| Day | What happened | Ordinary streak | Streak with a freeze |
| --- | --- | ---: | ---: |
| Jan 1 | First check-in | 1 | 1 |
| Jan 2 | Two entries on the same date | 2 | 2 |
| Jan 3 | First miss of January | 0 | 2 |
| Jan 4 | Another check-in | 1 | 3 |
| Jan 5 | Today is still open | 1 | 3 |

1. **checked_days** loops through pairs and keeps matching dates in a set.
   A set holds each value once, so the two entries on January 2 occupy one spot.
   Python date objects handle real calendar boundaries. **days_done** returns
   the size of the set, which is 3.
2. **daily_streaks** sorts the set. The gap from 1 to 2 is one day, so the
   counter grows to 2. The gap from 2 to 4 resets it to 1. The best stays 2.
   Yesterday was the 4th, so today still has time. The result is (2, 1).
3. **freeze_streaks** walks every date from the first hit to yesterday.
   January 3 spends January's freeze. The counter stays at 2. January 4
   makes it 3. The result is (3, 3). Try changing today to January 6.
   The 5th is now a second miss, so the result becomes (3, 0).
   The year and month together identify which freeze was spent.
4. **monday** subtracts a weekday number, from 0 on Monday to 6 on Sunday.
   **weekly_streaks** counts unique dates under each Monday. It visits every
   week, including empty ones. A completed week below target resets the run.
   The current week can increase the run but cannot break it. With a goal of
   two in January 2027, the 1st and 2nd qualify together. The 4th is a new
   Monday. On the 5th the answer is (1, 1).
5. **parse_date** converts slash dates into year, month and day numbers or
   checks that a dash date matches its standard spelling. Invalid calendar
   dates raise ValueError. **clean_log** catches that error and records the
   line number. It trims spaces and matches lowercase names to the spelling
   in the goals dictionary. For undo it searches
   from the last entry back to index 0. The loop's else runs only when no
   match caused a break. Enter the 4th, then the 1st, then undo. The 4th
   survives because the 1st was typed last.
6. **report** cleans once and visits every goal, even unused ones. The
   underscore discards the bad line list for this summary. The sort key
   uses negative day counts, then names. For example, (-4, "read") comes
   before (-2, "gym"). Equal counts use alphabetical order.

The main guard runs a report on the starter's RAW_LOG only when you launch tracker.py directly.
Importing it gives the checker access to the functions without starting a menu.
The app lives in app.py. Its dashboard calls report, its calendar marks each
date, and its save function writes a temporary file before replacing the old one.
The coach counts the last four completed weeks. For example, sorting the gym
counts `[2, 2, 1, 2]` gives `[1, 2, 2, 2]`. The second value is the highest
target met in at least three of those weeks.

## Check your understanding

In the Python prompt from the project folder, try the following. Change one date
at a time, predict the result, then run the calls again.

```python
from tracker import daily_streaks, freeze_streaks, clean_log

lines = ["1/1/2027, read", "1/2/2027, read", "1/2/2027, read", "1/4/2027, read"]
today = "2027-01-05"
log, bad = clean_log(lines, {"read": "daily"}, today)
print(len(log), bad)                          # 4 []
print(daily_streaks(log, "read", today))       # (2, 1)
print(freeze_streaks(log, "read", today))      # (3, 3)
```

Why keep four entries in the log if only three days count? Try adding an
undo for the January 4 entry and then one for January 2. One copy of January 2
survives. Converting the entire log to a set too early would lose that detail.

## One-minute video outline

- **0–10 seconds** Run `python app.py --demo`. Point to the reading streak.
- **10–22 seconds** Show checked_days and explain the repeated January 2.
- **22–38 seconds** Trace January 3 through freeze_streaks. Explain why a freeze
  preserves the count without increasing it.
- **38–50 seconds** Show the reverse loop in clean_log. Demonstrate why sorting
  the log before undo would remove the wrong entry.
- **50–60 seconds** Show the calendar and run the official checker.

Use your own words. Practice changing one input and predicting the new result.
Review any AI-assisted lines you cannot explain before submitting.

## Submission checklist

- Run both test commands in the README and check the commit history on GitHub.
- Verify the public repository opens while signed out and contains tracker.py at the root.
- Paste its repository link into Homeroom under Option 1. Leave the optional path blank.
- Record and review your video after submitting the final code. Replacing the code requires a new video.
- Start the official quiz only when ready. It locks the code and allows one attempt.
