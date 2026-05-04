"""Collection manager for habit objects.

The tracker is responsible for storing, finding, adding, deleting, and
serializing :class:`habits.habit.Habit` objects. Streak and reporting logic
belongs in the Habit and analytics modules, not here.
"""

from datetime import datetime
from typing import Dict, List, Optional

from habits.habit import Habit


class HabitTracker:
    """Manage a collection of habits by case-insensitive habit name."""

    def __init__(self, habits: Optional[List[Habit]] = None) -> None:
        """Create a tracker with an optional list of existing habits.

        Args:
            habits: Optional habits to store immediately.

        Raises:
            ValueError: If the initial list contains duplicate habit names when
                compared case-insensitively.
        """
        self._habits: Dict[str, Habit] = {}
        self.replace_habits(habits or [])

    def add_habit(self, name: str, description: str, periodicity: str) -> Habit:
        """Create and store a new habit.

        Habit names are unique case-insensitively, so ``"Read"`` and
        ``"read"`` are treated as the same habit name.

        Args:
            name: Short habit name.
            description: Detailed task specification.
            periodicity: Either ``"daily"`` or ``"weekly"``.

        Returns:
            The created Habit object.

        Raises:
            ValueError: If the habit data is invalid or the name already
                exists.
        """
        habit = Habit(name=name, description=description, periodicity=periodicity)
        key = _name_key(habit.name)
        if key in self._habits:
            raise ValueError("A habit with that name already exists.")

        self._habits[key] = habit
        return habit

    def delete_habit(self, name: str) -> bool:
        """Delete a habit by name, case-insensitively.

        Returns:
            True when a habit was deleted, otherwise False.
        """
        return self._habits.pop(_name_key(name), None) is not None

    def get_habit(self, name: str) -> Optional[Habit]:
        """Return a habit by name, case-insensitively.

        Returns:
            The matching Habit object, or None when no habit exists.
        """
        return self._habits.get(_name_key(name))

    def list_habits(self) -> List[Habit]:
        """Return a copy of all tracked habits as a list.

        The returned list can be modified by callers without changing the
        tracker's internal collection.
        """
        return list(self._habits.values())

    def check_off_habit(
        self, name: str, completed_at: Optional[datetime] = None
    ) -> bool:
        """Find a habit and check it off.

        Args:
            name: Habit name to find, case-insensitively.
            completed_at: Optional completion timestamp. If omitted, the Habit
                object records the current local time.

        Returns:
            True if the habit was found and checked off, otherwise False.
        """
        habit = self.get_habit(name)
        if habit is None:
            return False

        habit.check_off(completed_at)
        return True

    def replace_habits(self, habits: List[Habit]) -> None:
        """Replace the current collection with a new list of habits.

        This is useful when loading saved JSON data or resetting the tracker to
        predefined fixtures.

        Raises:
            ValueError: If the replacement list contains duplicate names when
                compared case-insensitively.
        """
        replacement: Dict[str, Habit] = {}
        for habit in habits:
            key = _name_key(habit.name)
            if key in replacement:
                raise ValueError("Habit collection contains duplicate names.")
            replacement[key] = habit

        self._habits = replacement

    def to_dict_list(self) -> List[dict]:
        """Convert all habits to a list of JSON-serializable dictionaries."""
        return [habit.to_dict() for habit in self.list_habits()]

    @classmethod
    def from_dict_list(cls, data: List[dict]) -> "HabitTracker":
        """Build a tracker from saved JSON-style habit dictionaries.

        Args:
            data: List of dictionaries accepted by ``Habit.from_dict``.

        Returns:
            A HabitTracker containing the deserialized habits.
        """
        return cls([Habit.from_dict(item) for item in data])


def _name_key(name: str) -> str:
    """Return the normalized dictionary key for a habit name."""
    return name.strip().casefold()
