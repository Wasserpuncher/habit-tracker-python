#!/usr/bin/env python3
"""
Personal Habit & Todo Tracker
A CLI tool to track daily habits, todos, and view progress statistics.
Stores data in JSON format with comprehensive error handling.
"""

import json
import os
import sys
import copy
from tempfile import NamedTemporaryFile
from datetime import datetime, timedelta
from pathlib import Path
from typing import Dict, List, Optional, Tuple
from enum import Enum


class Status(Enum):
    """Status for habits and todos."""
    PENDING = "pending"
    COMPLETED = "completed"
    SKIPPED = "skipped"


class HabitTracker:
    """Main class for managing habits and todos."""

    DATA_FILE = Path.home() / ".habit_tracker_data.json"
    DEFAULT_DATA = {
        "habits": [],
        "todos": [],
        "version": "1.0"
    }

    def __init__(self) -> None:
        """Initialize the habit tracker."""
        self.data = self._load_data()

    def _load_data(self) -> Dict:
        """Load data from file or create if not exists."""
        if self.DATA_FILE.exists():
            try:
                with open(self.DATA_FILE, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    self._validate_data(data)
                    return data
            except (json.JSONDecodeError, IOError) as e:
                raise RuntimeError(f"Failed to load data: {e}")
        # Return a deep copy to avoid shared references
        return copy.deepcopy(self.DEFAULT_DATA)

    def _validate_data(self, data: Dict) -> None:
        """Validate data structure."""
        if not isinstance(data, dict):
            raise ValueError("Data must be a dictionary")
        if "habits" not in data or "todos" not in data:
            raise ValueError("Data must contain 'habits' and 'todos' keys")
        if not isinstance(data["habits"], list) or not isinstance(data["todos"], list):
            raise ValueError("Habits and todos must be lists")

    def _save_data(self) -> None:
        """Save data to file."""
        temporary = None
        try:
            self.DATA_FILE.parent.mkdir(parents=True, exist_ok=True)
            with NamedTemporaryFile('w', dir=self.DATA_FILE.parent, encoding='utf-8', delete=False) as f:
                temporary = Path(f.name)
                json.dump(self.data, f, indent=2, ensure_ascii=False)
            os.replace(temporary, self.DATA_FILE)
        except IOError as e:
            raise RuntimeError(f"Failed to save data: {e}")
        finally:
            if temporary is not None and temporary.exists():
                temporary.unlink()

    def add_habit(self, name: str, frequency: str = "daily") -> None:
        """Add a new habit."""
        if not isinstance(name, str) or not name.strip():
            raise ValueError("Habit name must be a non-empty string")
        if frequency not in ["daily", "weekly"]:
            raise ValueError("Frequency must be 'daily' or 'weekly'")

        habit = {
            "id": self._generate_id(),
            "name": name.strip(),
            "frequency": frequency,
            "created": datetime.now().isoformat(),
            "completions": []
        }
        self.data["habits"].append(habit)
        self._save_data()

    def add_todo(self, title: str, priority: str = "medium") -> None:
        """Add a new todo."""
        if not isinstance(title, str) or not title.strip():
            raise ValueError("Todo title must be a non-empty string")
        if priority not in ["low", "medium", "high"]:
            raise ValueError("Priority must be 'low', 'medium', or 'high'")

        todo = {
            "id": self._generate_id(),
            "title": title.strip(),
            "priority": priority,
            "status": Status.PENDING.value,
            "created": datetime.now().isoformat(),
            "completed": None
        }
        self.data["todos"].append(todo)
        self._save_data()

    def complete_habit(self, habit_name: str, date: Optional[str] = None) -> None:
        """Mark a habit as completed for a specific date."""
        if date is None:
            date = datetime.now().strftime("%Y-%m-%d")

        habit = self._find_habit_by_name(habit_name)
        if not habit:
            raise ValueError(f"Habit '{habit_name}' not found")

        if date not in habit["completions"]:
            habit["completions"].append(date)
            self._save_data()

    def complete_todo(self, todo_id: int) -> None:
        """Mark a todo as completed."""
        todo = self._find_todo_by_id(todo_id)
        if not todo:
            raise ValueError(f"Todo with id {todo_id} not found")

        todo["status"] = Status.COMPLETED.value
        todo["completed"] = datetime.now().isoformat()
        self._save_data()

    def delete_habit(self, habit_name: str) -> None:
        """Delete a habit."""
        self.data["habits"] = [
            h for h in self.data["habits"] if h["name"].lower() != habit_name.lower()
        ]
        self._save_data()

    def delete_todo(self, todo_id: int) -> None:
        """Delete a todo."""
        self.data["todos"] = [t for t in self.data["todos"] if t["id"] != todo_id]
        self._save_data()

    def get_habit_stats(self, habit_name: str) -> Dict:
        """Get statistics for a habit."""
        habit = self._find_habit_by_name(habit_name)
        if not habit:
            raise ValueError(f"Habit '{habit_name}' not found")

        completions = habit["completions"]
        created = datetime.fromisoformat(habit["created"]).date()
        today = datetime.now().date()
        days_since_created = (today - created).days + 1
        weekly = habit["frequency"] == "weekly"
        step = 7 if weekly else 1

        # Weeks start on Monday and include the current week. A backdated
        # completion can extend the history, but a period counts only once.
        def period(day):
            return day - timedelta(days=day.weekday()) if weekly else day

        dates = (datetime.strptime(d, "%Y-%m-%d").date() for d in completions)
        periods = {period(day) for day in dates if day <= today}
        first = min(periods | {period(created), period(today)})
        elapsed = (period(today) - first).days // step + 1
        starts = [day.isoformat() for day in periods]

        return {
            "name": habit["name"],
            "frequency": habit["frequency"],
            "total_completions": len(completions),
            "days_since_created": days_since_created,
            "completion_rate": round(len(periods) / elapsed * 100, 1),
            "longest_streak": self._calculate_streak(starts, step),
            "current_streak": self._calculate_current_streak(starts, step)
        }

    def get_summary(self) -> Dict:
        """Get overall summary of habits and todos."""
        habits = self.data["habits"]
        todos = self.data["todos"]

        completed_todos = [t for t in todos if t["status"] == Status.COMPLETED.value]
        pending_todos = [t for t in todos if t["status"] == Status.PENDING.value]

        return {
            "total_habits": len(habits),
            "total_todos": len(todos),
            "completed_todos": len(completed_todos),
            "pending_todos": len(pending_todos),
            "completion_rate": round(len(completed_todos) / len(todos) * 100, 1) if todos else 0
        }

    def list_habits(self) -> List[Dict]:
        """List all habits."""
        return self.data["habits"]

    def list_todos(self, filter_by: Optional[str] = None) -> List[Dict]:
        """List todos, optionally filtered by status."""
        todos = self.data["todos"]
        if filter_by:
            if filter_by not in [s.value for s in Status]:
                raise ValueError(f"Invalid filter: {filter_by}")
            todos = [t for t in todos if t["status"] == filter_by]
        return todos

    def _find_habit_by_name(self, name: str) -> Optional[Dict]:
        """Find a habit by name (case-insensitive)."""
        for habit in self.data["habits"]:
            if habit["name"].lower() == name.lower():
                return habit
        return None

    def _find_todo_by_id(self, todo_id: int) -> Optional[Dict]:
        """Find a todo by id."""
        for todo in self.data["todos"]:
            if todo["id"] == todo_id:
                return todo
        return None

    def _generate_id(self) -> int:
        """Generate a unique id for todo."""
        all_ids = [h["id"] if "id" in h else 0 for h in self.data["habits"]]
        all_ids += [t["id"] for t in self.data["todos"]]
        return max(all_ids) + 1 if all_ids else 1

    @staticmethod
    def _calculate_streak(completions: List[str], step: int = 1) -> int:
        """Calculate the longest consecutive streak."""
        if not completions:
            return 0

        sorted_dates = sorted([datetime.strptime(d, "%Y-%m-%d") for d in completions])
        max_streak = 1
        current_streak = 1

        for i in range(1, len(sorted_dates)):
            if (sorted_dates[i] - sorted_dates[i - 1]).days == step:
                current_streak += 1
                max_streak = max(max_streak, current_streak)
            else:
                current_streak = 1

        return max_streak

    @staticmethod
    def _calculate_current_streak(completions: List[str], step: int = 1) -> int:
        """Calculate the current streak (from today backwards)."""
        if not completions:
            return 0

        sorted_dates = sorted([datetime.strptime(d, "%Y-%m-%d") for d in completions], reverse=True)
        today = datetime.now().date()
        if step == 7:
            today -= timedelta(days=today.weekday())

        streak = 0
        for i, date_obj in enumerate(sorted_dates):
            expected_date = today - timedelta(days=i * step)
            if date_obj.date() == expected_date:
                streak += 1
            else:
                break

        return streak


def print_habit(habit: Dict) -> str:
    """Format habit for printing."""
    return f"  - {habit['name']} ({habit['frequency']})"


def print_todo(todo: Dict) -> str:
    """Format todo for printing."""
    status_symbol = "[X]" if todo["status"] == Status.COMPLETED.value else "[ ]"
    priority_symbol = {"low": "*", "medium": "**", "high": "***"}[todo["priority"]]
    return f"  {status_symbol} {todo['title']} (ID: {todo['id']}) {priority_symbol}"


def main() -> int:
    """Main CLI function."""
    try:
        tracker = HabitTracker()

        if len(sys.argv) < 2:
            print_help()
            return 0

        command = sys.argv[1].lower()

        if command == "add-habit":
            if len(sys.argv) < 3:
                print("Usage: add-habit <name> [frequency]")
                return 1
            frequency = sys.argv[3].lower() if len(sys.argv) > 3 else "daily"
            tracker.add_habit(sys.argv[2], frequency)
            print(f"[OK] Habit '{sys.argv[2]}' added")

        elif command == "add-todo":
            if len(sys.argv) < 3:
                print("Usage: add-todo <title> [priority]")
                return 1
            priority = sys.argv[3].lower() if len(sys.argv) > 3 else "medium"
            tracker.add_todo(sys.argv[2], priority)
            print(f"[OK] Todo '{sys.argv[2]}' added")

        elif command == "complete-habit":
            if len(sys.argv) < 3:
                print("Usage: complete-habit <name> [date]")
                return 1
            date = sys.argv[3] if len(sys.argv) > 3 else None
            tracker.complete_habit(sys.argv[2], date)
            print(f"[OK] Habit '{sys.argv[2]}' marked as completed")

        elif command == "complete-todo":
            if len(sys.argv) < 3:
                print("Usage: complete-todo <id>")
                return 1
            try:
                todo_id = int(sys.argv[2])
                tracker.complete_todo(todo_id)
                print(f"[OK] Todo {todo_id} marked as completed")
            except ValueError:
                print("Error: Todo ID must be an integer")
                return 1

        elif command == "delete-habit":
            if len(sys.argv) < 3:
                print("Usage: delete-habit <name>")
                return 1
            tracker.delete_habit(sys.argv[2])
            print(f"[OK] Habit '{sys.argv[2]}' deleted")

        elif command == "delete-todo":
            if len(sys.argv) < 3:
                print("Usage: delete-todo <id>")
                return 1
            try:
                todo_id = int(sys.argv[2])
                tracker.delete_todo(todo_id)
                print(f"[OK] Todo {todo_id} deleted")
            except ValueError:
                print("Error: Todo ID must be an integer")
                return 1

        elif command == "habits":
            habits = tracker.list_habits()
            if habits:
                print("\n[HABITS]")
                for habit in habits:
                    print(print_habit(habit))
            else:
                print("No habits yet.")

        elif command == "todos":
            filter_status = sys.argv[2].lower() if len(sys.argv) > 2 else None
            todos = tracker.list_todos(filter_status)
            if todos:
                print("\n[TODOS]")
                for todo in todos:
                    print(print_todo(todo))
            else:
                print("No todos yet.")

        elif command == "stats":
            if len(sys.argv) < 3:
                print("Usage: stats <habit_name>")
                return 1
            stats = tracker.get_habit_stats(sys.argv[2])
            print(f"\n[STATS] {stats['name']}")
            print(f"  Frequency: {stats['frequency']}")
            print(f"  Days since created: {stats['days_since_created']}")
            print(f"  Total completions: {stats['total_completions']}")
            print(f"  Completion rate: {stats['completion_rate']}%")
            unit = "weeks" if stats["frequency"] == "weekly" else "days"
            print(f"  Longest streak: {stats['longest_streak']} {unit}")
            print(f"  Current streak: {stats['current_streak']} {unit}")

        elif command == "summary":
            summary = tracker.get_summary()
            print("\n[SUMMARY]")
            print(f"  Total habits: {summary['total_habits']}")
            print(f"  Total todos: {summary['total_todos']}")
            print(f"  Completed todos: {summary['completed_todos']}")
            print(f"  Pending todos: {summary['pending_todos']}")
            print(f"  Todo completion rate: {summary['completion_rate']}%")

        elif command == "help":
            print_help()

        else:
            print(f"Unknown command: {command}")
            print("Use 'help' for available commands")
            return 1

        return 0

    except (ValueError, RuntimeError) as e:
        print(f"Error: {e}", file=sys.stderr)
        return 1
    except KeyboardInterrupt:
        print("\nAborted.")
        return 1
    except Exception as e:
        print(f"Unexpected error: {e}", file=sys.stderr)
        return 1


def print_help() -> None:
    """Print help message."""
    print("""
Habit Tracker - CLI tool for tracking habits and todos

Commands:
  add-habit <name> [frequency]    Add a new habit (frequency: daily|weekly)
  add-todo <title> [priority]     Add a new todo (priority: low|medium|high)
  complete-habit <name> [date]    Mark habit as completed (date: YYYY-MM-DD)
  complete-todo <id>              Mark todo as completed
  delete-habit <name>             Delete a habit
  delete-todo <id>                Delete a todo
  habits                           List all habits
  todos [status]                  List todos (status: pending|completed|skipped)
  stats <habit_name>              Show statistics for a habit
  summary                          Show overall summary
  help                             Show this help message

Examples:
  habit_tracker.py add-habit "Morning Exercise" daily
  habit_tracker.py add-todo "Finish project" high
  habit_tracker.py complete-habit "Morning Exercise"
  habit_tracker.py stats "Morning Exercise"
  habit_tracker.py summary
    """)


if __name__ == "__main__":
    sys.exit(main())
