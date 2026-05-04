"""Interactive command-line interface for the Habit Tracking Application."""

from pathlib import Path

from habits import analytics
from habits.fixtures import load_fixtures_into_tracker
from habits.habit import Habit
from habits.storage import load_habits, save_habits
from habits.tracker import HabitTracker


DATA_FILE = Path(__file__).parent / "data" / "habits.json"


def main() -> None:
    """Run the interactive command-line habit tracker."""
    tracker = load_tracker_ui(DATA_FILE)

    while True:
        print_menu()
        choice = input("Choose an option: ").strip()

        if choice == "1":
            list_habits_ui(tracker)
        elif choice == "2":
            create_habit_ui(tracker)
        elif choice == "3":
            delete_habit_ui(tracker)
        elif choice == "4":
            check_off_ui(tracker)
        elif choice == "5":
            show_habits_by_periodicity_ui(tracker)
        elif choice == "6":
            show_longest_streak_all_ui(tracker)
        elif choice == "7":
            show_longest_streak_selected_ui(tracker)
        elif choice == "8":
            show_habit_summary_ui(tracker)
        elif choice == "9":
            load_fixture_data_ui(tracker)
        elif choice == "0":
            save_habits(tracker.list_habits(), DATA_FILE)
            print("Habits saved. Goodbye.")
            break
        else:
            print("Please choose a valid menu option.")


def load_tracker_ui(path: Path) -> HabitTracker:
    """Load habits from disk and optionally seed fixture data when empty."""
    try:
        tracker = HabitTracker(load_habits(path))
    except ValueError as exc:
        print(f"Could not load saved habit data: {exc}")
        print("Starting with an empty tracker.")
        tracker = HabitTracker()

    if not tracker.list_habits():
        answer = input("No habits found. Load predefined fixture habits? (y/n): ")
        if answer.strip().lower() in {"y", "yes"}:
            load_fixtures_into_tracker(tracker)
            print("Predefined fixture habits loaded.")

    return tracker


def print_menu() -> None:
    """Print the main command menu."""
    print("\nHabit Tracker")
    print("1. List all habits")
    print("2. Create a new habit")
    print("3. Delete a habit")
    print("4. Check off a habit")
    print("5. Show habits by periodicity")
    print("6. Show longest streak across all habits")
    print("7. Show longest streak for a selected habit")
    print("8. Show habit summary")
    print("9. Load predefined fixture data")
    print("0. Save and exit")


def display_habit(habit: Habit) -> None:
    """Print one habit with status and streak information."""
    created_date = habit.created_at.date().isoformat()
    broken = "yes" if habit.is_broken() else "no"
    print(
        f"{habit.name} | {habit.periodicity} | created {created_date} | "
        f"completions: {len(habit.completions)} | "
        f"current streak: {habit.current_streak()} | "
        f"longest streak: {habit.longest_streak()} | broken: {broken}"
    )


def list_habits_ui(tracker: HabitTracker) -> None:
    """List all currently tracked habits."""
    habits = analytics.list_all_habits(tracker.list_habits())
    if not habits:
        print("No habits are currently tracked.")
        return

    for habit in habits:
        display_habit(habit)


def create_habit_ui(tracker: HabitTracker) -> None:
    """Prompt for habit details and create a new habit."""
    name = input("Habit name: ").strip()
    description = input("Description: ").strip()
    periodicity = input("Periodicity (daily/weekly): ").strip().lower()

    if periodicity not in {"daily", "weekly"}:
        print("Periodicity must be either 'daily' or 'weekly'.")
        return

    try:
        habit = tracker.add_habit(name, description, periodicity)
    except ValueError as exc:
        print(f"Could not create habit: {exc}")
        return

    print(f"Created habit '{habit.name}'.")


def delete_habit_ui(tracker: HabitTracker) -> None:
    """Prompt for a habit name and delete it if it exists."""
    if not tracker.list_habits():
        print("No habits are currently tracked.")
        return

    name = input("Habit name to delete: ").strip()
    if tracker.delete_habit(name):
        print("Habit deleted.")
    else:
        print("No habit exists with that name.")


def check_off_ui(tracker: HabitTracker) -> None:
    """Prompt for a habit name and check it off for the current time."""
    if not tracker.list_habits():
        print("No habits are currently tracked.")
        return

    name = input("Habit name to check off: ").strip()
    habit = tracker.get_habit(name)
    if habit is None:
        print("No habit exists with that name.")
        return

    if tracker.check_off_habit(name):
        print(f"Checked off '{habit.name}' at {habit.completions[-1].isoformat()}.")
    else:
        print("No habit exists with that name.")


def show_habits_by_periodicity_ui(tracker: HabitTracker) -> None:
    """Prompt for a periodicity and show matching habits."""
    periodicity = input("Periodicity (daily/weekly): ").strip().lower()
    try:
        habits = analytics.list_habits_by_periodicity(
            tracker.list_habits(), periodicity
        )
    except ValueError as exc:
        print(exc)
        return

    if not habits:
        print("No habits found for that periodicity.")
        return

    for habit in habits:
        display_habit(habit)


def show_longest_streak_all_ui(tracker: HabitTracker) -> None:
    """Show the longest streak value across all habits."""
    streak = analytics.longest_streak_all(tracker.list_habits())
    print(f"Longest streak across all habits: {streak}")


def show_longest_streak_selected_ui(tracker: HabitTracker) -> None:
    """Prompt for a habit name and show its longest streak."""
    name = input("Habit name: ").strip()
    streak = analytics.longest_streak_for_habit(tracker.list_habits(), name)
    if streak is None:
        print("No habit exists with that name.")
        return

    habit = tracker.get_habit(name)
    display_name = habit.name if habit is not None else name
    print(f"Longest streak for '{display_name}': {streak}")


def show_habit_summary_ui(tracker: HabitTracker) -> None:
    """Show total habit counts and the longest overall streak."""
    summary = analytics.summarize_habits(tracker.list_habits())
    print(f"Total habits: {summary['total']}")
    print(f"Daily habits: {summary['daily']}")
    print(f"Weekly habits: {summary['weekly']}")
    print(f"Longest overall streak: {summary['longest_overall_streak']}")


def load_fixture_data_ui(tracker: HabitTracker) -> None:
    """Replace current habits with the predefined four-week fixture data."""
    answer = input("Replace current habits with predefined fixtures? (y/n): ")
    if answer.strip().lower() not in {"y", "yes"}:
        print("Fixture data was not loaded.")
        return

    load_fixtures_into_tracker(tracker)
    print("Predefined fixture data loaded.")


if __name__ == "__main__":
    main()
