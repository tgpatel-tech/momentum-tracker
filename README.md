# Momentum

Track habits from the terminal. Log a check-in, undo a mistake, or open the monthly calendar to see how your streak built up.

## Run

Requires Python 3.9 or newer. No dependencies to install.

```sh
python app.py
```

Use `python app.py --demo` to try the sample data. Your own check-ins stay in `progress.json`, which Git ignores.

## How streaks work

Each date counts once per habit. For daily goals, the first missed day each month freezes the streak. For weekly goals, you choose how many days to check in from Monday through Sunday.

```text
READ   /   January 2027
  Mo   Tu   We   Th   Fr   Sa   Su
                      1+   2+   3F
  4+   5?   6.   7.   8.   9.  10.
```

Reading on January 1, 2 and 4 gives a **three-day streak**. The freeze on January 3 keeps it going without adding a day. January 5 is still open.

## Tests

```sh
python check.py
python -m unittest -v
```

[Streak logic](tracker.py) · [Terminal app](app.py) · [Code walkthrough](docs/WALKTHROUGH.md)
