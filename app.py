"""Momentum • A terminal companion for tracker.py."""

from datetime import date

from data import GOALS
from tracker import checked_days, clean_log, monday, report


def dashboard(lines, goals, today):
    checkins, _ = clean_log(lines, goals, today)
    start = monday(date.fromisoformat(today))
    print(f"\nYOUR PROGRESS   /   {today}")
    for name, total, best, current, unit in report(lines, goals, today):
        days = checked_days(checkins, name)
        hits = sum(day >= start for day in days)
        goal = goals[name]
        target = 7 if goal == "daily" else goal
        filled = min(hits, target)
        bar = "#" * filled + "." * (target - filled)
        print(f"\n{name.upper()}   {total} days done")
        print(f"  This week  [{bar}] {hits}/{target}")
        print(f"  Streak in {unit}   Current {current}   Best {best}")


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
            print(f"★ Milestone! {current} {unit} in a row for {name}.")


def main():
    goals, lines = GOALS.copy(), []
    print("\n  M O M E N T U M    /    Small steps. Big results.")
    while True:
        today = date.today().isoformat()
        print("\n  1 Check in       2 Progress       4 Undo")
        print("  5 Add goal       6 Exit")
        choice = input("Choose > ").strip()
        if choice == "6":
            return
        if choice == "2":
            dashboard(lines, goals, today)
        elif choice == "5":
            add_goal(goals)
        elif choice in ("1", "4"):
            print("Goals • " + " / ".join(goals))
            name = input("Resolution > ").strip().lower()
            if name not in goals:
                print("Unknown resolution.")
                continue
            update(lines, goals, today, name, choice == "4")
        else:
            print("Choose a listed number.")


if __name__ == "__main__":
    main()
