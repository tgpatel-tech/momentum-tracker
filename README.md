# Momentum

A terminal habit tracker for daily resolutions and weekly goals. Built from the
[Code2College starter](https://github.com/Code2College-Content/resolution-tracker-starter).
See [the original assignment](ASSESSMENT.md) and [the walkthrough](WALKTHROUGH.md).

## Run with Python 3.9 or newer

```sh
python app.py
python check.py
python -m unittest -v
```

The first command starts the app. The others run the official checks and 11 additional tests.
No packages to install. The assessment entry point is **tracker.py**.

## Try a month in under a minute

1. Choose **1** and enter **read** and **2024-02-26**. Repeat for **2024-02-29**.
2. Choose **3**, **read**, then **2024-02**. Look for `26+  27F  28-  29+`.
   The 27th used the freeze. Missing the 28th broke the streak.
3. Choose **4** and **read** to undo the second entry. Repeat to undo the first.
4. Choose **5** to add a resolution with a daily goal or a weekly target of 1–7.
   A seven-day weekly target uses weeks and has no freeze.
5. Press Enter at a date prompt to use today. Choose **2** to see current and
   best streaks, plus this week's progress. Milestones mark 3, 7, 14 and 30 days or weeks.

Changes are saved beside the app in ignored `progress.json`. Keep it private.
Avoid running two copies at once. If loading fails, back up that file and
check its contents before restarting. The app skips duplicate check-ins.
The assessment parser keeps duplicates so undo removes exactly one entry.

The app starts with the three starter goals and an empty log. It uses the
computer's local date. The checker uses fixed sample dates for reproducible tests.
