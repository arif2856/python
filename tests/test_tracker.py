"""Deterministic tests for the HabitTracker collection manager."""

from datetime import datetime

import pytest

from habits.habit import Habit
from habits.tracker import HabitTracker


CREATED_AT = datetime(2026, 1, 5, 8, 0)


def make_habit(name: str = "Read") -> Habit:
    """Create a simple daily habit for tracker tests."""
    return Habit(name, "Read 20 pages.", "daily", CREATED_AT)


def test_tracker_starts_empty() -> None:
    """A new tracker starts with no habits."""
    assert HabitTracker().list_habits() == []


def test_add_habit() -> None:
    """Adding a habit returns and stores the created habit."""
    tracker = HabitTracker()

    habit = tracker.add_habit("Read", "Read 20 pages.", "daily")

    assert habit == tracker.get_habit("Read")
    assert tracker.list_habits() == [habit]


def test_reject_duplicate_habit_name_case_insensitively() -> None:
    """Duplicate names are rejected regardless of letter case."""
    tracker = HabitTracker([make_habit("Read")])

    with pytest.raises(ValueError):
        tracker.add_habit("read", "Read something else.", "daily")


def test_get_habit_case_insensitively() -> None:
    """Habit lookup is case-insensitive."""
    habit = make_habit("Read")
    tracker = HabitTracker([habit])

    assert tracker.get_habit("READ") == habit


def test_delete_existing_habit() -> None:
    """Deleting an existing habit returns True and removes it."""
    tracker = HabitTracker([make_habit("Read")])

    assert tracker.delete_habit("read") is True
    assert tracker.list_habits() == []


def test_delete_missing_habit_returns_false() -> None:
    """Deleting a missing habit returns False."""
    assert HabitTracker().delete_habit("missing") is False


def test_check_off_existing_habit() -> None:
    """Checking off an existing habit records the timestamp."""
    habit = make_habit("Read")
    tracker = HabitTracker([habit])
    timestamp = datetime(2026, 1, 6, 20, 0)

    assert tracker.check_off_habit("read", timestamp) is True
    assert habit.completions == [timestamp]


def test_check_off_missing_habit_returns_false() -> None:
    """Checking off a missing habit returns False."""
    assert HabitTracker().check_off_habit("missing") is False


def test_list_habits_returns_list() -> None:
    """list_habits returns a list copy."""
    habit = make_habit("Read")
    tracker = HabitTracker([habit])

    listed = tracker.list_habits()
    listed.clear()

    assert isinstance(listed, list)
    assert tracker.list_habits() == [habit]


def test_replace_habits_works() -> None:
    """replace_habits swaps the current collection."""
    tracker = HabitTracker([make_habit("Read")])
    replacement = Habit("Clean", "Clean room weekly.", "weekly", CREATED_AT)

    tracker.replace_habits([replacement])

    assert tracker.get_habit("Read") is None
    assert tracker.list_habits() == [replacement]


def test_to_dict_list_works() -> None:
    """Tracker serializes habits as a list of dictionaries."""
    tracker = HabitTracker([make_habit("Read")])

    data = tracker.to_dict_list()

    assert isinstance(data, list)
    assert data[0]["name"] == "Read"


def test_from_dict_list_works() -> None:
    """Tracker builds itself from serialized habit dictionaries."""
    habit = make_habit("Read")

    tracker = HabitTracker.from_dict_list([habit.to_dict()])

    assert tracker.get_habit("read") == habit
