"""Domain model for one habit and its completion streaks.

The :class:`Habit` class is intentionally small and explicit. It stores the
data required by the application and provides the habit-specific calculations
that depend on a habit's periodicity.
"""

from dataclasses import dataclass, field
from datetime import date, datetime, timedelta
from typing import Any, Dict, Iterable, List, Optional, Tuple


VALID_PERIODICITIES = ("daily", "weekly")
WeekKey = Tuple[int, int]


@dataclass
class Habit:
    """Represent one daily or weekly habit.

    Attributes:
        name: Short habit name shown to the user.
        description: More detailed task specification for the habit.
        periodicity: Tracking interval. Must be either ``"daily"`` or
            ``"weekly"``.
        created_at: Date and time when the habit was created.
        completions: Completion timestamps recorded when the habit is checked
            off. Multiple completions in the same day or ISO week are stored,
            but streak calculations count them once per period.
    """

    name: str
    description: str
    periodicity: str
    created_at: datetime = field(default_factory=datetime.now)
    completions: List[datetime] = field(default_factory=list)

    def __post_init__(self) -> None:
        """Normalize and validate habit fields after dataclass initialization.

        Raises:
            ValueError: If name, description, periodicity, created_at, or any
                completion timestamp is invalid.
        """
        self.name = self.name.strip()
        self.description = self.description.strip()
        self.periodicity = self.periodicity.strip().lower()

        if not self.name:
            raise ValueError("Habit name must not be empty.")
        if not self.description:
            raise ValueError("Habit description must not be empty.")
        if self.periodicity not in VALID_PERIODICITIES:
            raise ValueError("Periodicity must be either 'daily' or 'weekly'.")
        if not isinstance(self.created_at, datetime):
            raise ValueError("created_at must be a datetime value.")

        if not isinstance(self.completions, list):
            self.completions = list(self.completions)
        if not all(isinstance(item, datetime) for item in self.completions):
            raise ValueError("All completions must be datetime values.")

        self.completions.sort()

    def check_off(self, completed_at: Optional[datetime] = None) -> None:
        """Add one completion timestamp.

        Args:
            completed_at: Optional timestamp to record. When omitted, the
                current local date and time is used.

        Raises:
            ValueError: If ``completed_at`` is not a datetime value.
        """
        timestamp = completed_at or datetime.now()
        if not isinstance(timestamp, datetime):
            raise ValueError("completed_at must be a datetime value.")

        self.completions.append(timestamp)
        self.completions.sort()

    def completion_period_keys(self) -> List[Any]:
        """Return unique period keys for recorded completions.

        Daily habits return ``date`` objects. Weekly habits return
        ``(iso_year, iso_week)`` tuples. The result is sorted and contains each
        completed day or week only once, even if the user checked off the habit
        multiple times in that period.
        """
        if self.periodicity == "daily":
            return sorted({_daily_key(completion) for completion in self.completions})
        return sorted({_weekly_key(completion) for completion in self.completions})

    def longest_streak(self) -> int:
        """Return the longest consecutive completion streak.

        For daily habits, consecutive means one completion period per calendar
        day. For weekly habits, consecutive means one completion period per ISO
        calendar week, including correct handling of year boundaries.
        """
        keys = self.completion_period_keys()
        if not keys:
            return 0

        best = 1
        current = 1

        for previous, key in zip(keys, keys[1:]):
            if self.periodicity == "weekly":
                expected = _next_week_key(previous)
            else:
                expected = previous + timedelta(days=1)

            if key == expected:
                current += 1
            else:
                current = 1
            best = max(best, current)

        return best

    def current_streak(self, reference_date: Optional[date] = None) -> int:
        """Return the active streak ending near the reference period.

        Daily habits count backwards only if the latest completed period is
        today or yesterday. Weekly habits count backwards only if the latest
        completed ISO week is the current week or previous week. If the latest
        completion is older than that, the current streak is ``0``.
        """
        keys = self.completion_period_keys()
        if not keys:
            return 0

        today = reference_date or date.today()
        latest = keys[-1]

        if self.periodicity == "daily":
            allowed_latest = {today, today - timedelta(days=1)}
            if latest not in allowed_latest:
                return 0
            return _count_backwards(keys, latest, lambda key: key - timedelta(days=1))

        current_week = _weekly_key(today)
        previous_week = _previous_week_key(current_week)
        if latest not in {current_week, previous_week}:
            return 0
        return _count_backwards(keys, latest, _previous_week_key)

    def is_broken(self, reference_date: Optional[date] = None) -> bool:
        """Return whether the habit has missed its current grace period.

        A daily habit is not broken when it has a completion today or
        yesterday. A weekly habit is not broken when it has a completion in the
        current or previous ISO week.

        New habits with no completions are broken only after the creation
        period has passed: after the creation day for daily habits, and after
        the creation ISO week for weekly habits.
        """
        today = reference_date or date.today()
        keys = set(self.completion_period_keys())

        if self.periodicity == "daily":
            active_keys = {today, today - timedelta(days=1)}
            if keys:
                return keys.isdisjoint(active_keys)
            return today > _daily_key(self.created_at)

        current_week = _weekly_key(today)
        previous_week = _previous_week_key(current_week)
        active_weeks = {current_week, previous_week}
        if keys:
            return keys.isdisjoint(active_weeks)
        return _week_key_to_monday(current_week) > _week_key_to_monday(
            _weekly_key(self.created_at)
        )

    def to_dict(self) -> Dict[str, Any]:
        """Serialize the habit to JSON-compatible primitive values."""
        return {
            "name": self.name,
            "description": self.description,
            "periodicity": self.periodicity,
            "created_at": self.created_at.isoformat(),
            "completions": [completion.isoformat() for completion in self.completions],
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "Habit":
        """Deserialize a habit from a dictionary.

        Args:
            data: Dictionary containing ``name``, ``description``,
                ``periodicity``, ``created_at``, and optional ``completions``.

        Raises:
            ValueError: If required fields are missing or malformed.
        """
        try:
            name = str(data["name"])
            description = str(data["description"])
            periodicity = str(data["periodicity"])
            created_at = datetime.fromisoformat(str(data["created_at"]))
        except KeyError as exc:
            raise ValueError("Habit data is missing a required field.") from exc
        except ValueError as exc:
            raise ValueError("Habit data contains an invalid datetime.") from exc

        completion_values = data.get("completions", [])
        if not isinstance(completion_values, list):
            raise ValueError("Habit completions must be a list.")

        try:
            completions = [
                datetime.fromisoformat(str(value)) for value in completion_values
            ]
        except ValueError as exc:
            raise ValueError("Habit data contains an invalid completion datetime.") from exc

        return cls(
            name=name,
            description=description,
            periodicity=periodicity,
            created_at=created_at,
            completions=completions,
        )


def _daily_key(dt: datetime) -> date:
    """Return the calendar date key for a datetime."""
    return dt.date()


def _weekly_key(dt: Any) -> WeekKey:
    """Return the ISO ``(year, week)`` key for a date or datetime value."""
    iso = dt.isocalendar()
    return (iso[0], iso[1])


def _next_week_key(year_week: WeekKey) -> WeekKey:
    """Return the ISO week key immediately after ``year_week``."""
    return _weekly_key(_week_key_to_monday(year_week) + timedelta(weeks=1))


def _previous_week_key(year_week: WeekKey) -> WeekKey:
    """Return the ISO week key immediately before ``year_week``."""
    return _weekly_key(_week_key_to_monday(year_week) - timedelta(weeks=1))


def _week_key_to_monday(year_week: WeekKey) -> date:
    """Return the Monday date for an ISO ``(year, week)`` key.

    The calculation avoids ``date.fromisocalendar`` so the project remains
    compatible with Python 3.7.
    """
    year, week = year_week
    fourth_of_january = date(year, 1, 4)
    first_iso_monday = fourth_of_january - timedelta(
        days=fourth_of_january.isoweekday() - 1
    )
    return first_iso_monday + timedelta(weeks=week - 1)


def _count_backwards(
    keys: Iterable[Any],
    latest: Any,
    previous_key: Any,
) -> int:
    """Count a consecutive streak backwards from the latest key."""
    key_set = set(keys)
    streak = 0
    current = latest

    while current in key_set:
        streak += 1
        current = previous_key(current)

    return streak
