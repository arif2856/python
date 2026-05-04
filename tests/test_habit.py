"""Deterministic tests for the Habit dataclass."""

from datetime import date, datetime

import pytest

from habits.habit import Habit


CREATED_AT = datetime(2026, 1, 5, 8, 0)


def test_create_valid_daily_habit() -> None:
    """A valid daily habit is created with normalized fields."""
    habit = Habit(" Drink Water ", " Drink two liters. ", "DAILY", CREATED_AT)

    assert habit.name == "Drink Water"
    assert habit.description == "Drink two liters."
    assert habit.periodicity == "daily"
    assert habit.created_at == CREATED_AT
    assert habit.completions == []


def test_create_valid_weekly_habit() -> None:
    """A valid weekly habit is created with normalized periodicity."""
    habit = Habit("Budget", "Review the weekly budget.", " weekly ", CREATED_AT)

    assert habit.periodicity == "weekly"


def test_invalid_periodicity_raises_value_error() -> None:
    """Unsupported periodicity values are rejected."""
    with pytest.raises(ValueError):
        Habit("Read", "Read 20 pages.", "monthly")


def test_empty_name_raises_value_error() -> None:
    """Empty habit names are rejected."""
    with pytest.raises(ValueError):
        Habit("   ", "Read 20 pages.", "daily")


def test_empty_description_raises_value_error() -> None:
    """Empty habit descriptions are rejected."""
    with pytest.raises(ValueError):
        Habit("Read", "   ", "daily")


def test_check_off_adds_timestamp() -> None:
    """Checking off a habit appends the provided datetime."""
    habit = Habit("Read", "Read 20 pages.", "daily", CREATED_AT)
    timestamp = datetime(2026, 1, 6, 20, 0)

    habit.check_off(timestamp)

    assert habit.completions == [timestamp]


def test_to_dict_serializes_properly() -> None:
    """Habit data serializes with ISO datetime strings."""
    completion = datetime(2026, 1, 6, 20, 0)
    habit = Habit("Read", "Read 20 pages.", "daily", CREATED_AT, [completion])

    data = habit.to_dict()

    assert data == {
        "name": "Read",
        "description": "Read 20 pages.",
        "periodicity": "daily",
        "created_at": "2026-01-05T08:00:00",
        "completions": ["2026-01-06T20:00:00"],
    }


def test_from_dict_deserializes_properly() -> None:
    """Habit data deserializes from ISO datetime strings."""
    habit = Habit.from_dict(
        {
            "name": "Read",
            "description": "Read 20 pages.",
            "periodicity": "daily",
            "created_at": "2026-01-05T08:00:00",
            "completions": ["2026-01-06T20:00:00"],
        }
    )

    assert habit == Habit(
        "Read",
        "Read 20 pages.",
        "daily",
        CREATED_AT,
        [datetime(2026, 1, 6, 20, 0)],
    )


def test_multiple_completions_in_same_daily_period_count_once() -> None:
    """Daily period keys deduplicate multiple completions on the same day."""
    habit = Habit(
        "Read",
        "Read 20 pages.",
        "daily",
        CREATED_AT,
        [
            datetime(2026, 1, 6, 8, 0),
            datetime(2026, 1, 6, 20, 0),
            datetime(2026, 1, 7, 20, 0),
        ],
    )

    assert habit.completion_period_keys() == [date(2026, 1, 6), date(2026, 1, 7)]


def test_daily_longest_streak_for_consecutive_days() -> None:
    """Consecutive daily completions produce the matching longest streak."""
    habit = Habit(
        "Read",
        "Read 20 pages.",
        "daily",
        CREATED_AT,
        [
            datetime(2026, 1, 5, 20, 0),
            datetime(2026, 1, 6, 20, 0),
            datetime(2026, 1, 7, 20, 0),
        ],
    )

    assert habit.longest_streak() == 3


def test_daily_longest_streak_with_gap() -> None:
    """A missing day splits a daily streak."""
    habit = Habit(
        "Read",
        "Read 20 pages.",
        "daily",
        CREATED_AT,
        [
            datetime(2026, 1, 5, 20, 0),
            datetime(2026, 1, 6, 20, 0),
            datetime(2026, 1, 8, 20, 0),
            datetime(2026, 1, 9, 20, 0),
            datetime(2026, 1, 10, 20, 0),
        ],
    )

    assert habit.longest_streak() == 3


def test_weekly_longest_streak_for_consecutive_weeks() -> None:
    """Consecutive ISO weeks produce the matching weekly streak."""
    habit = Habit(
        "Clean",
        "Clean room weekly.",
        "weekly",
        CREATED_AT,
        [
            datetime(2026, 1, 5, 10, 0),
            datetime(2026, 1, 12, 10, 0),
            datetime(2026, 1, 19, 10, 0),
            datetime(2026, 1, 26, 10, 0),
        ],
    )

    assert habit.longest_streak() == 4


def test_weekly_longest_streak_with_missed_week() -> None:
    """A missing ISO week splits a weekly streak."""
    habit = Habit(
        "Budget",
        "Review budget weekly.",
        "weekly",
        CREATED_AT,
        [
            datetime(2026, 1, 5, 10, 0),
            datetime(2026, 1, 12, 10, 0),
            datetime(2026, 1, 26, 10, 0),
        ],
    )

    assert habit.longest_streak() == 2


def test_current_streak_daily_works() -> None:
    """Daily current streak counts backward from today or yesterday."""
    habit = Habit(
        "Read",
        "Read 20 pages.",
        "daily",
        CREATED_AT,
        [
            datetime(2026, 1, 7, 20, 0),
            datetime(2026, 1, 8, 20, 0),
            datetime(2026, 1, 9, 20, 0),
        ],
    )

    assert habit.current_streak(date(2026, 1, 10)) == 3


def test_current_streak_weekly_works() -> None:
    """Weekly current streak counts backward from current or previous week."""
    habit = Habit(
        "Clean",
        "Clean room weekly.",
        "weekly",
        CREATED_AT,
        [
            datetime(2026, 1, 5, 10, 0),
            datetime(2026, 1, 12, 10, 0),
            datetime(2026, 1, 19, 10, 0),
        ],
    )

    assert habit.current_streak(date(2026, 1, 27)) == 3


def test_broken_daily_habit_detection_works() -> None:
    """Daily habits are broken when today and yesterday are both missing."""
    habit = Habit(
        "Read",
        "Read 20 pages.",
        "daily",
        CREATED_AT,
        [datetime(2026, 1, 8, 20, 0)],
    )

    assert habit.is_broken(date(2026, 1, 9)) is False
    assert habit.is_broken(date(2026, 1, 10)) is True


def test_broken_weekly_habit_detection_works() -> None:
    """Weekly habits are broken when current and previous week are both missing."""
    habit = Habit(
        "Clean",
        "Clean room weekly.",
        "weekly",
        CREATED_AT,
        [datetime(2026, 1, 5, 10, 0)],
    )

    assert habit.is_broken(date(2026, 1, 13)) is False
    assert habit.is_broken(date(2026, 1, 26)) is True
