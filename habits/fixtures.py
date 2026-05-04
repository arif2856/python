"""Fixture data for the IU habit tracking portfolio project.

The module provides exactly five predefined habits and four weeks of example
tracking data, satisfying the IU DLBDSOOFPP01 project requirement for seeded
habits and realistic test data.
"""

from datetime import datetime, timedelta
from typing import List, Set

from habits.habit import Habit
from habits.tracker import HabitTracker


FIXTURE_START = datetime(2026, 1, 5, 8, 0, 0)


def create_predefined_habits() -> List[Habit]:
    """Return exactly five predefined habits with four weeks of data.

    The fixture period begins on Monday, 2026-01-05 at 08:00. Daily habits use
    28 days of example completions. Weekly habits use four ISO weeks. The data
    intentionally includes both perfect streaks and missed periods so streak
    and broken-habit logic can be tested meaningfully.
    """
    return [
        Habit(
            name="Drink Water",
            description="Drink at least two liters of water during the day.",
            periodicity="daily",
            created_at=FIXTURE_START,
            completions=_daily_completions(missing_days=set(), hour=19),
        ),
        Habit(
            name="Morning Exercise",
            description="Complete a short morning workout or stretching routine.",
            periodicity="daily",
            created_at=FIXTURE_START,
            completions=_daily_completions(missing_days={5, 12, 20}, hour=7),
        ),
        Habit(
            name="Read 20 Pages",
            description="Read at least 20 pages from a book or study material.",
            periodicity="daily",
            created_at=FIXTURE_START,
            completions=_daily_completions(missing_days={6, 14, 15, 23}, hour=21),
        ),
        Habit(
            name="Weekly Room Cleaning",
            description="Clean and organize the room once per week.",
            periodicity="weekly",
            created_at=FIXTURE_START,
            completions=_weekly_completions(skipped_weeks=set(), day_offset=5),
        ),
        Habit(
            name="Weekly Budget Review",
            description="Review spending and update the weekly budget plan.",
            periodicity="weekly",
            created_at=FIXTURE_START,
            completions=_weekly_completions(skipped_weeks={2}, day_offset=6),
        ),
    ]


def load_fixtures_into_tracker(tracker: HabitTracker) -> None:
    """Replace a tracker collection with the predefined IU fixture habits.

    This helper is useful for demos, tests, and first-run setup. It replaces
    existing tracker contents with exactly five predefined habits containing
    four weeks of example tracking data.
    """
    tracker.replace_habits(create_predefined_habits())


def _daily_completions(missing_days: Set[int], hour: int) -> List[datetime]:
    """Return 28 days of daily completion timestamps excluding missed offsets."""
    return [
        FIXTURE_START + timedelta(days=offset, hours=hour - FIXTURE_START.hour)
        for offset in range(28)
        if offset not in missing_days
    ]


def _weekly_completions(
    skipped_weeks: Set[int], day_offset: int
) -> List[datetime]:
    """Return four weeks of weekly completion timestamps excluding skipped weeks."""
    return [
        FIXTURE_START + timedelta(weeks=week, days=day_offset, hours=10)
        for week in range(4)
        if week not in skipped_weeks
    ]
