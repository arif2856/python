# Python Habit Tracking Application

## Project Description

This project is a backend-only Python habit tracking application with an
interactive command-line interface. It allows users to create, delete, list, and
check off daily or weekly habits. The system also provides analytics for habit
streaks, filtering, and summary reporting.

The application stores habit data in JSON, includes predefined fixture data, and
is supported by a pytest test suite. It is designed to be simple to run,
understand, and evaluate as an academic portfolio project.

## Assignment Context

This application was developed for the IU module:

**DLBDSOOFPP01 - Object-Oriented and Functional Programming with Python**

The project demonstrates both object-oriented and functional programming
concepts in Python. The core habit domain is modeled with classes, while the
analytics module uses pure functions that do not mutate application state.

## Key Features

- Backend-only Python system with no GUI dependency.
- Simple interactive CLI built with `input()`.
- Create multiple daily and weekly habits.
- Delete habits by name.
- Check off habits at the current time.
- Store habit name, description, periodicity, creation timestamp, and completion timestamps.
- Calculate longest streaks and current streaks.
- Detect whether a habit is broken.
- Filter habits by periodicity.
- Persist all habit data in JSON.
- Load 5 predefined habits with 4 weeks of example tracking data.
- Run automated tests with pytest.

## Object-Oriented Programming Design

The object-oriented part of the application is centered on two main classes.

### `Habit`

The `Habit` class represents one habit. It stores:

- `name`
- `description`
- `periodicity`
- `created_at`
- `completions`

It also contains behavior related to a single habit, such as:

- checking off a habit
- generating completion period keys
- calculating the longest streak
- calculating the current streak
- detecting whether the habit is broken
- serializing and deserializing habit data

### `HabitTracker`

The `HabitTracker` class manages a collection of `Habit` objects. It is
responsible for:

- adding habits
- rejecting duplicate habit names case-insensitively
- deleting habits
- finding habits
- listing habits
- replacing the current habit collection
- converting habits to and from dictionaries for storage

Analytics logic is intentionally not placed inside `HabitTracker`, keeping the
class focused on collection management.

## Functional Programming Analytics

The `habits/analytics.py` module uses pure functions. These functions receive
habit data as input and return calculated results without modifying habit
objects or global state.

Implemented analytics include:

- listing all habits
- listing habits by periodicity
- finding the longest streak across all habits
- finding the longest streak for a selected habit
- generating a struggle report
- summarizing total, daily, weekly, and longest streak values

This separation demonstrates functional programming principles while keeping
the rest of the application easy to understand.

## Project Structure

```text
oofpp_habits_project/
├── README.md
├── requirements.txt
├── main.py
├── data/
│   └── habits.json
├── habits/
│   ├── __init__.py
│   ├── habit.py
│   ├── tracker.py
│   ├── analytics.py
│   ├── storage.py
│   └── fixtures.py
└── tests/
    ├── test_habit.py
    ├── test_tracker.py
    ├── test_analytics.py
    └── test_storage.py
```

## Installation Instructions

Python 3.7 or newer is required.

### macOS

Open Terminal and run:

```bash
cd oofpp_habits_project
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

### Windows Command Prompt

Open Command Prompt and run:

```bat
cd oofpp_habits_project
py -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

### Windows PowerShell

Open PowerShell and run:

```powershell
cd oofpp_habits_project
py -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

If PowerShell blocks activation, run this command in the same PowerShell window
and then activate the virtual environment again:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
```

## How to Run the Application

After installation and virtual environment activation, run:

### macOS

```bash
python main.py
```

or:

```bash
python3 main.py
```

### Windows

```powershell
py main.py
```

The application opens an interactive menu in the terminal.

## CLI Usage Guide

The command-line interface provides this menu:

```text
1. List all habits
2. Create a new habit
3. Delete a habit
4. Check off a habit
5. Show habits by periodicity
6. Show longest streak across all habits
7. Show longest streak for a selected habit
8. Show habit summary
9. Load predefined fixture data
0. Save and exit
```

Each listed habit displays:

- name
- periodicity
- created date
- total completions
- current streak
- longest streak
- broken status

Invalid input, duplicate habit names, unknown habits, and unsupported
periodicity values are handled with user-friendly messages.

## Predefined Fixture Data

The project includes 5 predefined habits:

- Drink Water, daily
- Morning Exercise, daily
- Read 20 Pages, daily
- Weekly Room Cleaning, weekly
- Weekly Budget Review, weekly

The fixture data covers 4 weeks beginning on Monday, 2026-01-05. It includes:

- daily habits with 28 days of example tracking data
- one daily habit with a perfect 28-day streak
- daily habits with missed days
- weekly habits across 4 ISO weeks
- one weekly habit with a 4-week streak
- one weekly habit with a missed week

This data supports testing and demonstration of streak and broken-habit logic.

## Data Persistence

Habit data is stored in:

```text
data/habits.json
```

The JSON structure is:

```json
{
  "habits": [
    {
      "name": "Drink Water",
      "description": "Drink at least two liters of water during the day.",
      "periodicity": "daily",
      "created_at": "2026-01-05T08:00:00",
      "completions": ["2026-01-05T19:00:00"]
    }
  ]
}
```

Datetime values are stored as ISO 8601 strings. The storage module uses atomic
save logic by writing to a temporary file first and then replacing the target
file.

## Running Tests

The project uses pytest for automated testing.

After installing dependencies, run:

```bash
pytest
```

or:

```bash
python -m pytest
```

On systems where `python` is not available, use:

```bash
python3 -m pytest
```

The test suite covers:

- habit validation and streak logic
- tracker collection behavior
- functional analytics
- JSON storage
- predefined fixture data

## Example Commands

Create and activate a virtual environment on macOS:

```bash
python3 -m venv .venv
source .venv/bin/activate
```

Install dependencies:

```bash
pip install -r requirements.txt
```

Run the application:

```bash
python main.py
```

Run tests:

```bash
pytest
```

Deactivate the virtual environment:

```bash
deactivate
```

## Technologies Used

- Python 3.7+
- Standard library modules:
  - `dataclasses`
  - `datetime`
  - `json`
  - `pathlib`
  - `tempfile`
  - `typing`
- pytest for unit testing
- JSON for persistence
- Command-line interface using `input()`

## Limitations and Possible Future Improvements

Current limitations:

- The application is backend-only and terminal-based.
- There is no user authentication.
- The CLI accepts only current-time check-offs.
- Habit names are used as unique identifiers.
- Data is stored in a local JSON file rather than a database.

Possible future improvements:

- Add editing of existing habits.
- Add custom completion timestamps through the CLI.
- Add monthly or custom periodicities.
- Add export reports in CSV format.
- Add a graphical interface or web interface.
- Add richer analytics, such as completion rate per habit.

## Author / Student Placeholder

**Author:** Arif Hossian

**Student ID:** 102210309

**Module:** DLBDSOOFPP01 - Object-Oriented and Functional Programming with Python

