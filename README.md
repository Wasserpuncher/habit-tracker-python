# Habit Tracker

A comprehensive CLI tool for tracking daily habits and todos with advanced statistics and persistent storage.

## Features

- **Habit Management**: Track daily or weekly habits with completion history
- **Todo Management**: Organize tasks by priority (low, medium, high)
- **Statistics**: Calculate streaks (longest & current), completion rates, and progress tracking
- **Persistent Storage**: Automatically saves data to JSON file
- **Filtering**: View todos by status (pending, completed, skipped)
- **Summary Dashboard**: Get overview of all your habits and todos

## Installation

```bash
# No external dependencies required - uses only Python standard library
python habit_tracker.py help
```

## Usage

### Add a Habit
```bash
python habit_tracker.py add-habit "Morning Exercise" daily
python habit_tracker.py add-habit "Weekly Review" weekly
```

### Add a Todo
```bash
python habit_tracker.py add-todo "Finish project" high
python habit_tracker.py add-todo "Code review" medium
```

### Mark Habit as Completed
```bash
python habit_tracker.py complete-habit "Morning Exercise"
python habit_tracker.py complete-habit "Morning Exercise" 2024-01-15
```

### Mark Todo as Completed
```bash
python habit_tracker.py complete-todo 1
```

### View Your Data
```bash
python habit_tracker.py habits
python habit_tracker.py todos
python habit_tracker.py todos pending
python habit_tracker.py todos completed
```

### Get Statistics
```bash
python habit_tracker.py stats "Morning Exercise"
python habit_tracker.py summary
```

### Delete Items
```bash
python habit_tracker.py delete-habit "Morning Exercise"
python habit_tracker.py delete-todo 1
```

## Commands

| Command | Usage | Example |
|---------|-------|---------|
| `add-habit` | Add a new habit | `add-habit "Exercise" daily` |
| `add-todo` | Add a new todo | `add-todo "Project" high` |
| `complete-habit` | Mark habit as completed | `complete-habit "Exercise"` |
| `complete-todo` | Mark todo as completed | `complete-todo 1` |
| `delete-habit` | Delete a habit | `delete-habit "Exercise"` |
| `delete-todo` | Delete a todo | `delete-todo 1` |
| `habits` | List all habits | `habits` |
| `todos` | List todos (optionally filtered) | `todos pending` |
| `stats` | Show habit statistics | `stats "Exercise"` |
| `summary` | Show overall summary | `summary` |
| `help` | Display help message | `help` |

## Data Storage

Data is automatically saved to `~/.habit_tracker_data.json` in JSON format. Each tracker instance loads and persists data automatically.

### Data Structure
```json
{
  "habits": [
    {
      "id": 1,
      "name": "Morning Exercise",
      "frequency": "daily",
      "created": "2024-12-20T10:30:00",
      "completions": ["2024-12-20", "2024-12-19"]
    }
  ],
  "todos": [
    {
      "id": 1,
      "title": "Finish project",
      "priority": "high",
      "status": "pending",
      "created": "2024-12-20T10:30:00",
      "completed": null
    }
  ],
  "version": "1.0"
}
```

## Statistics

Get insights into your progress:

- **Days Since Created**: How long you've been tracking the habit
- **Total Completions**: Number of times completed
- **Completion Rate**: Percentage of days completed
- **Longest Streak**: Maximum consecutive days completed
- **Current Streak**: Current consecutive days completed

## Testing

Run the comprehensive test suite:

```bash
python test_habit_tracker.py
```

The test suite includes:
- 40 unit tests covering all functionality
- Edge case testing (unicode, long names, large datasets)
- Data persistence verification
- CLI interface testing

All tests pass with 100% success rate.

## Requirements

- Python 3.7+
- No external dependencies (uses only Python standard library)

## License

MIT License

## Author

Created with Python for personal productivity tracking.
