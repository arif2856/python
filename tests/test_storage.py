"""Deterministic tests for JSON storage and fixture data."""

import json
from datetime import datetime

import pytest

from habits.fixtures import create_predefined_habits
from habits.habit import Habit
from habits.storage import load_habits, save_habits


CREATED_AT = datetime(2026, 1, 5, 8, 0)


def make_habit() -> Habit:
    """Create a deterministic habit for storage tests."""
    return Habit(
        "Read",
        "Read 20 pages.",
        "daily",
        CREATED_AT,
        [datetime(2026, 1, 5, 20, 0)],
    )


def test_load_missing_file_returns_empty_list(tmp_path) -> None:
    """Loading a missing file returns an empty list."""
    assert load_habits(tmp_path / "missing.json") == []


def test_save_creates_file(tmp_path) -> None:
    """Saving habits creates the target JSON file."""
    path = tmp_path / "habits.json"

    save_habits([make_habit()], path)

    assert path.exists()


def test_save_and_load_roundtrip(tmp_path) -> None:
    """A saved habit can be loaded back as the same Habit object."""
    path = tmp_path / "habits.json"
    habit = make_habit()

    save_habits([habit], path)

    assert load_habits(path) == [habit]


def test_invalid_json_raises_value_error(tmp_path) -> None:
    """Invalid JSON raises a clear ValueError."""
    path = tmp_path / "habits.json"
    path.write_text("{invalid json", encoding="utf-8")

    with pytest.raises(ValueError, match="Invalid JSON"):
        load_habits(path)


def test_missing_habits_key_raises_value_error(tmp_path) -> None:
    """A JSON object without the habits key is invalid."""
    path = tmp_path / "habits.json"
    path.write_text(json.dumps({"items": []}), encoding="utf-8")

    with pytest.raises(ValueError, match="habits"):
        load_habits(path)


def test_habits_key_not_list_raises_value_error(tmp_path) -> None:
    """The habits key must contain a list."""
    path = tmp_path / "habits.json"
    path.write_text(json.dumps({"habits": "not a list"}), encoding="utf-8")

    with pytest.raises(ValueError, match="habits"):
        load_habits(path)


def test_fixture_creates_exactly_five_habits() -> None:
    """Fixture data contains exactly five predefined habits."""
    assert len(create_predefined_habits()) == 5


def test_fixture_includes_daily_and_weekly_habits() -> None:
    """Fixture data includes both daily and weekly periodicities."""
    periodicities = {habit.periodicity for habit in create_predefined_habits()}

    assert periodicities == {"daily", "weekly"}


def test_fixture_includes_four_weeks_of_data() -> None:
    """Fixture habits contain 28-day daily data and 4-week weekly examples."""
    habits = {habit.name: habit for habit in create_predefined_habits()}

    assert len(habits["Drink Water"].completions) == 28
    assert habits["Drink Water"].longest_streak() == 28
    assert len(habits["Weekly Room Cleaning"].completions) == 4
    assert habits["Weekly Room Cleaning"].longest_streak() == 4
    assert len(habits["Weekly Budget Review"].completions) == 3


def test_storage_creates_parent_directory_automatically(tmp_path) -> None:
    """Saving creates missing parent directories automatically."""
    path = tmp_path / "nested" / "data" / "habits.json"

    save_habits([], path)

    assert path.exists()
