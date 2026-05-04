"""JSON persistence for habit data.

Storage functions are deliberately separate from business logic. They only
translate between Habit objects and a readable JSON file format.
"""

import json
import tempfile
from pathlib import Path
from typing import Iterable, List, Union

from habits.habit import Habit


DEFAULT_DATA_PATH = Path("data/habits.json")
PathLike = Union[Path, str]


def load_habits(path: PathLike = DEFAULT_DATA_PATH) -> List[Habit]:
    """Load habits from a JSON file.

    The expected JSON format is a dictionary with one top-level ``"habits"``
    key containing a list of habit dictionaries. Missing files are treated as
    an empty habit collection.

    Args:
        path: File path to read from. Defaults to ``data/habits.json``.

    Returns:
        A list of deserialized Habit objects.

    Raises:
        ValueError: If the file contains invalid JSON, the top-level structure
            is wrong, or any habit record cannot be deserialized.
    """
    data_path = Path(path)
    if not data_path.exists():
        return []

    try:
        with data_path.open("r", encoding="utf-8") as file:
            payload = json.load(file)
    except json.JSONDecodeError as exc:
        raise ValueError(f"Invalid JSON in habit data file: {data_path}") from exc

    if not isinstance(payload, dict):
        raise ValueError("Habit data JSON must be an object with a 'habits' key.")

    habit_data = payload.get("habits")
    if not isinstance(habit_data, list):
        raise ValueError("Habit data JSON must contain a 'habits' list.")

    try:
        return [Habit.from_dict(item) for item in habit_data]
    except (TypeError, ValueError) as exc:
        raise ValueError("Habit data JSON contains invalid habit records.") from exc


def save_habits(
    habits: Iterable[Habit], path: PathLike = DEFAULT_DATA_PATH
) -> None:
    """Atomically save habits to a JSON file.

    The parent directory is created when needed. Data is written to a temporary
    file in the same directory first, then moved into place with
    ``Path.replace()`` so a partial write is not left behind as the target file.

    Args:
        habits: Habit objects to serialize.
        path: File path to write to. Defaults to ``data/habits.json``.
    """
    data_path = Path(path)
    data_path.parent.mkdir(parents=True, exist_ok=True)
    payload = {"habits": [habit.to_dict() for habit in habits]}

    with tempfile.NamedTemporaryFile(
        "w", encoding="utf-8", dir=str(data_path.parent), delete=False
    ) as temp_file:
        json.dump(payload, temp_file, indent=2)
        temp_file.write("\n")
        temp_path = Path(temp_file.name)

    temp_path.replace(data_path)
