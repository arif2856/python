"""Deterministic tests for pure analytics functions."""

from datetime import datetime
from typing import List

import pytest

from habits.analytics import (
    list_all_habits,
    list_habits_by_periodicity,
    longest_streak_all,
    longest_streak_for_habit,
    struggle_report,
    summarize_habits,
)
from habits.habit import Habit


CREATED_AT = datetime(2026, 1, 5, 8, 0)


def make_habits() -> List[Habit]:
    """Create deterministic habits for analytics tests."""
    return [
        Habit(
            "Daily Perfect",
            "Complete every day.",
            "daily",
            CREATED_AT,
            [
                datetime(2026, 1, 5, 9, 0),
                datetime(2026, 1, 6, 9, 0),
                datetime(2026, 1, 7, 9, 0),
            ],
        ),
        Habit(
            "Daily Gap",
            "Miss one day.",
            "daily",
            CREATED_AT,
            [
                datetime(2026, 1, 5, 9, 0),
                datetime(2026, 1, 7, 9, 0),
            ],
        ),
        Habit(
            "Weekly Clean",
            "Clean weekly.",
            "weekly",
            CREATED_AT,
            [
                datetime(2026, 1, 5, 9, 0),
                datetime(2026, 1, 12, 9, 0),
            ],
        ),
    ]


def test_list_all_habits() -> None:
    """All habits are returned as a new list."""
    habits = make_habits()

    listed = list_all_habits(habits)

    assert listed == habits
    assert listed is not habits


def test_filter_daily_habits() -> None:
    """Daily filtering returns only daily habits."""
    daily = list_habits_by_periodicity(make_habits(), "daily")

    assert [habit.name for habit in daily] == ["Daily Perfect", "Daily Gap"]


def test_filter_weekly_habits() -> None:
    """Weekly filtering returns only weekly habits."""
    weekly = list_habits_by_periodicity(make_habits(), "WEEKLY")

    assert [habit.name for habit in weekly] == ["Weekly Clean"]


def test_invalid_periodicity_raises_value_error() -> None:
    """Invalid analytics periodicity filters are rejected."""
    with pytest.raises(ValueError):
        list_habits_by_periodicity(make_habits(), "monthly")


def test_longest_streak_all_returns_correct_max() -> None:
    """The maximum longest streak is returned across all habits."""
    assert longest_streak_all(make_habits()) == 3


def test_longest_streak_all_empty_returns_zero() -> None:
    """Empty input has no longest streak."""
    assert longest_streak_all([]) == 0


def test_longest_streak_for_habit_returns_correct_value() -> None:
    """Selected habit streak lookup is case-insensitive."""
    assert longest_streak_for_habit(make_habits(), "weekly clean") == 2


def test_longest_streak_for_habit_missing_returns_none() -> None:
    """Missing habit names return None."""
    assert longest_streak_for_habit(make_habits(), "missing") is None


def test_summarize_habits_returns_correct_counts() -> None:
    """Summary includes total, daily, weekly, and longest overall streak."""
    assert summarize_habits(make_habits()) == {
        "total": 3,
        "daily": 2,
        "weekly": 1,
        "longest_overall_streak": 3,
    }


def test_struggle_report_returns_list_without_mutation() -> None:
    """Struggle report returns tuples and leaves habits unchanged."""
    habits = make_habits()
    before = [habit.to_dict() for habit in habits]

    report = struggle_report(habits)

    assert isinstance(report, list)
    assert all(isinstance(item, tuple) for item in report)
    assert [habit.to_dict() for habit in habits] == before


def test_analytics_functions_do_not_modify_input_habits() -> None:
    """Analytics functions are pure with respect to habit objects."""
    habits = make_habits()
    before = [habit.to_dict() for habit in habits]

    list_all_habits(habits)
    list_habits_by_periodicity(habits, "daily")
    longest_streak_all(habits)
    longest_streak_for_habit(habits, "Daily Perfect")
    summarize_habits(habits)

    assert [habit.to_dict() for habit in habits] == before
