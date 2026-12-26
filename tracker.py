# New Year's Resolution Tracker
# Write your program in this file. It's the one you turn in.
# Work in order: Level 1 first, then 2, 3, 4, 5. Run "python check.py" any time.
#
# Plan: collect unique dates, count runs by day or week, then clean
# typed entries before building the report. Keep repeats until after undo.

from datetime import date, timedelta

from data import CHECKINS, GOALS, RAW_LOG, TODAY


# -------- Level 1 --------
def checked_days(checkins, resolution):
    days = set()
    for stamp, name in checkins:
        if name == resolution:
            days.add(date.fromisoformat(stamp))
    return days


def days_done(checkins, resolution):
    return len(checked_days(checkins, resolution))


# -------- Level 2 --------
def daily_streaks(checkins, resolution, today):
    today = date.fromisoformat(today)
    previous = None
    longest = current = 0
    for day in sorted(checked_days(checkins, resolution)):
        if day > today:
            break
        if previous and (day - previous).days == 1:
            current += 1
        else:
            current = 1
        longest = max(longest, current)
        previous = day

    # A run ending yesterday is still alive.
    if previous and (today - previous).days > 1:
        current = 0
    return longest, current


# -------- Level 3 --------
def freeze_streaks(checkins, resolution, today):
    days = checked_days(checkins, resolution)
    if not days:
        return 0, 0

    today = date.fromisoformat(today)
    day = min(days)
    frozen_month = None
    longest = current = 0
    while day < today:
        month = (day.year, day.month)
        if day in days:
            current += 1
            longest = max(longest, current)
        elif month != frozen_month:
            # Spend the freeze even if the streak is already zero.
            frozen_month = month
        else:
            current = 0
        day += timedelta(days=1)

    if today in days:
        current += 1
    return max(longest, current), current


# -------- Level 4 --------
def monday(day):
    return day - timedelta(days=day.weekday())


def weekly_streaks(checkins, resolution, per_week, today):
    today = date.fromisoformat(today)
    counts = {}
    for day in checked_days(checkins, resolution):
        if day <= today:
            week = monday(day)
            counts[week] = counts.get(week, 0) + 1

    this_week = monday(today)
    week = min(counts, default=this_week)
    longest = current = 0
    # Visit empty weeks too, since they break a streak.
    while week < this_week:
        if counts.get(week, 0) >= per_week:
            current += 1
            longest = max(longest, current)
        else:
            current = 0
        week += timedelta(weeks=1)

    if counts.get(this_week, 0) >= per_week:
        current += 1
    return max(longest, current), current


# -------- Level 5 --------
def parse_date(stamp):
    if "/" in stamp:
        month, day, year = stamp.split("/")
        if not (1 <= len(month) <= 2 and 1 <= len(day) <= 2 and len(year) == 4):
            raise ValueError("Expected M/D/YYYY")
        if not (month + day + year).isdecimal():
            raise ValueError("Expected numbers")
        return date(int(year), int(month), int(day))

    day = date.fromisoformat(stamp)
    if day.isoformat() != stamp:
        raise ValueError("Expected YYYY-MM-DD")
    return day


def clean_log(lines, goals, today):
    today = date.fromisoformat(today)
    checkins = []
    bad_lines = []
    for number, line in enumerate(lines, start=1):
        parts = line.lower().split(",")
        if len(parts) != 2:
            bad_lines.append(number)
            continue
        stamp, name = parts[0].strip(), parts[1].strip()
        if name not in goals:
            bad_lines.append(number)
            continue

        if stamp == "undo":
            # Search backwards in typing order, even for backdated entries.
            for index in range(len(checkins) - 1, -1, -1):
                if checkins[index][1] == name:
                    checkins.pop(index)
                    break
            else:
                bad_lines.append(number)
            continue

        try:
            day = parse_date(stamp)
        except ValueError:
            bad_lines.append(number)
            continue
        if day > today:
            bad_lines.append(number)
        else:
            checkins.append((day.isoformat(), name))
    return checkins, bad_lines


def report(lines, goals, today):
    checkins, _ = clean_log(lines, goals, today)
    rows = []
    for name, goal in goals.items():
        days = days_done(checkins, name)
        if goal == "daily":
            longest, current = freeze_streaks(checkins, name, today)
            unit = "days"
        else:
            longest, current = weekly_streaks(checkins, name, goal, today)
            unit = "weeks"
        rows.append((name, days, longest, current, unit))

    rows.sort(key=lambda row: (-row[1], row[0]))
    return rows


if __name__ == "__main__":
    # Try your functions here.
    print(days_done(CHECKINS, "read"))
