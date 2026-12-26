"""Momentum • A terminal companion for tracker.py."""

import argparse
import calendar
import json
import sys
from datetime import date, timedelta
from pathlib import Path

from data import GOALS
from tracker import checked_days, clean_log, monday, report


SAVE = Path(__file__).with_name("progress.json")


def save(goals, lines, path=SAVE):
    # Replace only after the entire new file has been written.
    temporary = path.with_suffix(".tmp")
    data = {"goals": goals, "lines": lines}
    temporary.write_text(json.dumps(data, indent=2), encoding="utf-8")
    temporary.replace(path)


def load(path=SAVE):
    if not path.exists():
        return GOALS.copy(), []
    data = json.loads(path.read_text(encoding="utf-8"))
    goals, lines = data["goals"], data["lines"]
    if not isinstance(goals, dict) or not isinstance(lines, list):
        raise ValueError("Invalid save format")
    for name, goal in goals.items():
        if not name or not name.isprintable() or "," in name or name != name.strip().lower():
            raise ValueError("Invalid goal name")
        if goal != "daily" and not (type(goal) is int and 1 <= goal <= 7):
            raise ValueError("Invalid weekly target")
    if not all(isinstance(line, str) for line in lines):
        raise ValueError("Invalid log")
    _, bad = clean_log(lines, goals, date.today().isoformat())
    if bad:
        raise ValueError(f"Review saved entries {bad}")
    return goals, lines


def goal_label(goal):
    if goal == "daily":
        return "daily"
    return "1 day/week" if goal == 1 else f"{goal} days/week"


def month_view(lines, goals, name, today, month):
    checkins, _ = clean_log(lines, goals, today)
    days = checked_days(checkins, name)
    now = date.fromisoformat(today)
    first = min(days, default=now)
    daily = goals[name] == "daily"
    freeze_used = False
    print(f"\n{name.upper()}   /   {month:%B %Y}")
    print("  Mo   Tu   We   Th   Fr   Sa   Su")
    for week in calendar.monthcalendar(month.year, month.month):
        cells = []
        for number in week:
            if number == 0:
                cells.append("    ")
                continue
            day = month.replace(day=number)
            if day in days:
                mark = "+"
            elif day > now:
                mark = "."
            elif day == now:
                mark = "?"
            elif not daily or day < first:
                mark = " "
            elif not freeze_used:
                mark = "F"
                freeze_used = True
            else:
                mark = "-"
            cells.append(f"{number:3}{mark}")
        print(" ".join(cells))
    print("+ done   ? today open   . upcoming")
    if daily:
        print("F freeze   - missed   blank before first check-in")
    else:
        print(f"Goal of {goal_label(goals[name])}. Blank dates are rest days.")


def weekly_tip(days, start):
    """Find a target met in at least three of the last four full weeks."""
    first_monday = start - timedelta(weeks=4)
    if not days or min(days) > first_monday:
        return ""

    counts = [0, 0, 0, 0]
    for day in days:
        if first_monday <= day < start:
            week = (day - first_monday).days // 7
            counts[week] += 1

    # Leave out the slowest week. The other three all reached this target.
    target = sorted(counts)[1]
    if target == 0:
        return "Try 1 day/week. At least two of the last four weeks were empty."
    met = sum(count >= target for count in counts)
    return f"Suggested target: {goal_label(target)} (met in {met} of 4 full weeks)."


def dashboard(lines, goals, today):
    checkins, _ = clean_log(lines, goals, today)
    now = date.fromisoformat(today)
    start = monday(now)
    print(f"\nYOUR PROGRESS   /   {today}")
    print("-" * 48)
    for name, total, best, current, unit in report(lines, goals, today):
        days = checked_days(checkins, name)
        hits = sum(day >= start for day in days)
        goal = goals[name]
        target = 7 if goal == "daily" else goal
        filled = min(hits, target)
        bar = "#" * filled + "." * (target - filled)
        print(f"\n{name.upper()}  /  {goal_label(goal)}  /  Days done {total}")
        if goal == "daily":
            status = "Done today" if now in days else "Open today"
        else:
            status = "Goal met" if hits >= target else f"{target - hits} to go"
        print(f"  This week  [{bar}] {hits}/{target}   {status}")
        print(f"  Streak in {unit}   Current {current}   Best {best}")
        tip = weekly_tip(days, start)
        if tip:
            print(f"  Coach   {tip}")


def demo():
    """Show the walkthrough example without opening the personal save."""
    today = "2027-01-05"
    goals = {"read": "daily", "gym": 2}
    lines = ["1/1/2027,read", "1/2/2027,Read", "1/2/2027,read", "1/4/2027,read",
             "12/7/2026,gym", "12/9/2026,gym", "12/14/2026,gym", "12/16/2026,gym",
             "12/21/2026,gym", "12/28/2026,gym", "12/30/2026,gym", "1/4/2027,gym"]
    print("MOMENTUM  /  Demo with sample check-ins")
    dashboard(lines, goals, today)
    month_view(lines, goals, "read", today, date.fromisoformat(today))
    print("Jan 2 counts once. Jan 3 saves the streak without adding a day.")


def add_goal(goals):
    name = input("New resolution > ").strip().lower()
    if not name or not name.isprintable() or "," in name or name in goals:
        print("Use a new name without commas.")
        return
    goal = input("Enter daily or a weekly target of 1 to 7 > ").strip().lower()
    if goal in ("1", "2", "3", "4", "5", "6", "7"):
        goal = int(goal)
    elif goal != "daily":
        print("Invalid goal.")
        return
    goals[name] = goal
    print(f"Added {name}.")


def update(lines, goals, today, name, undo):
    stamp = "undo" if undo else input("Date (Enter for today, or YYYY-MM-DD) > ").strip()
    if not undo and (stamp.lower() == "undo" or "," in stamp):
        print("Enter a date.")
        return
    entry = f"{stamp or today}, {name}"
    before, _ = clean_log(lines, goals, today)
    after, bad = clean_log(lines + [entry], goals, today)
    if bad:
        print("Nothing to undo." if undo else "Use a valid date through today.")
        return
    if not undo and len(checked_days(after, name)) == len(checked_days(before, name)):
        print("Already checked in for that date.")
        return

    old = {row[0]: row[3] for row in report(lines, goals, today)}
    lines.append(entry)
    print("Undid the last entry." if undo else f"Logged {name}.")
    for habit, _, _, current, unit in report(lines, goals, today):
        if habit == name and current > old[name] and current in (3, 7, 14, 30):
            print(f"* Milestone! {current} {unit} in a row for {name}.")


def main():
    goals, lines = load()
    print("\n  M O M E N T U M    /    Small steps. Big results.")
    while True:
        today = date.today().isoformat()
        print("\n  1 Check in       2 Progress       3 Calendar")
        print("  4 Undo           5 Add goal       6 Save and exit")
        choice = input("Choose > ").strip()
        if choice == "6":
            save(goals, lines)
            return
        if choice == "2":
            dashboard(lines, goals, today)
        elif choice == "5":
            add_goal(goals)
        elif choice in ("1", "3", "4"):
            for name, goal in goals.items():
                print(f"  {name} ({goal_label(goal)})")
            name = input("Resolution > ").strip().lower()
            if name not in goals:
                print("Unknown resolution.")
                continue
            if choice == "3":
                month = input("Month (YYYY-MM, Enter for this month) > ").strip()
                try:
                    start = date.fromisoformat((month or today[:7]) + "-01")
                except ValueError:
                    print("Use YYYY-MM.")
                    continue
                month_view(lines, goals, name, today, start)
                continue
            update(lines, goals, today, name, choice == "4")
        else:
            print("Choose a listed number.")
        if choice in ("1", "4", "5"):
            save(goals, lines)


if __name__ == "__main__":
    # Older terminals may lack a character used in a custom goal's name.
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(errors="replace")
    parser = argparse.ArgumentParser(description="Momentum resolution tracker")
    parser.add_argument("--demo", action="store_true", help="Show a sample month without saving")
    args = parser.parse_args()
    try:
        if args.demo:
            demo()
        else:
            main()
    except (ValueError, KeyError, TypeError, OSError) as error:
        raise SystemExit(f"Check {SAVE}. Could not load or save progress ({error}).")
    except (KeyboardInterrupt, EOFError):
        print("\nGoodbye.")
