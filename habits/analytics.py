"""Pure analytics functions for habit tracking data.

This module follows functional programming principles: every public function
receives habit data as input, returns a new value, and does not mutate habit
objects, read files, print output, request input, or depend on global state.
"""

from typing import Dict, Iterable, List, Optional, Tuple

from habits.habit import Habit, VALID_PERIODICITIES


def list_all_habits(habits: Iterable[Habit]) -> List[Habit]:
    """Return all habits as a new list.

    The function is pure: it only consumes the provided iterable and returns a
    list copy. It does not modify the original collection or any Habit object.
    """
    return list(habits)


def list_habits_by_periodicity(
    habits: Iterable[Habit], periodicity: str
) -> List[Habit]:
    """Return habits that match a validated periodicity.

    Args:
        habits: Habit objects to filter.
        periodicity: Required periodicity, either ``"daily"`` or ``"weekly"``.

    Raises:
        ValueError: If periodicity is not supported.
    """
    normalized = periodicity.strip().lower()
    if normalized not in VALID_PERIODICITIES:
        raise ValueError("Periodicity must be either 'daily' or 'weekly'.")

    return [habit for habit in habits if habit.periodicity == normalized]


def longest_streak_all(habits: Iterable[Habit]) -> int:
    """Return the highest longest streak across all habits.

    Empty input returns ``0``. The calculation delegates streak logic to each
    Habit object and combines the results without mutating anything.
    """
    return max((habit.longest_streak() for habit in habits), default=0)


def longest_streak_for_habit(
    habits: Iterable[Habit], habit_name: str
) -> Optional[int]:
    """Return the longest streak for a named habit.

    Search is case-insensitive. If no habit with the given name exists, the
    function returns ``None`` instead of raising so callers can decide how to
    present missing data.
    """
    normalized_name = habit_name.strip().casefold()
    matching_streaks = (
        habit.longest_streak()
        for habit in habits
        if habit.name.casefold() == normalized_name
    )
    return next(matching_streaks, None)


def struggle_report(habits: Iterable[Habit]) -> List[Tuple[str, int, bool]]:
    """Return a sorted report of habit difficulty signals.

    Each tuple contains ``(habit name, longest streak, is broken)``. Broken
    habits appear first, and habits with lower longest streaks appear earlier
    inside each broken/not-broken group.
    """
    report = [
        (habit.name, habit.longest_streak(), habit.is_broken()) for habit in habits
    ]
    return sorted(report, key=lambda item: (not item[2], item[1], item[0].casefold()))


def summarize_habits(habits: Iterable[Habit]) -> Dict[str, int]:
    """Return summary counts and the longest overall streak.

    The iterable is materialized once so the individual summary values can be
    derived from the same snapshot without consuming a generator multiple times.
    """
    habit_list = list(habits)
    daily_count = sum(1 for habit in habit_list if habit.periodicity == "daily")
    weekly_count = sum(1 for habit in habit_list if habit.periodicity == "weekly")

    return {
        "total": len(habit_list),
        "daily": daily_count,
        "weekly": weekly_count,
        "longest_overall_streak": longest_streak_all(habit_list),
    }
