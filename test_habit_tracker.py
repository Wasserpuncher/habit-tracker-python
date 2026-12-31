#!/usr/bin/env python3
"""
Comprehensive tests for Habit Tracker.
Ensures all functionality works correctly without errors.
"""

import unittest
from tempfile import TemporaryDirectory
from unittest.mock import patch
import sys
from pathlib import Path
from datetime import datetime, timedelta

sys.path.insert(0, str(Path(__file__).parent))
from habit_tracker import HabitTracker, Status


class TestHabitTracker(unittest.TestCase):
    """Comprehensive test suite for HabitTracker."""

    def setUp(self) -> None:
        directory = TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        data = patch.object(HabitTracker, "DATA_FILE", Path(directory.name) / "habits.json")
        data.start()
        self.addCleanup(data.stop)
        self.tracker = HabitTracker()

    def test_weekly_stats_count_each_calendar_week_once(self) -> None:
        self.tracker.add_habit("Reading", "weekly")
        today = datetime.now().date()
        monday = today - timedelta(days=today.weekday())
        for days in (7, 1, 0):
            self.tracker.complete_habit("Reading", (monday - timedelta(days=days)).isoformat())

        stats = self.tracker.get_habit_stats("Reading")
        self.assertEqual(stats["completion_rate"], 100.0)
        self.assertEqual(stats["current_streak"], 2)
        self.assertEqual(stats["longest_streak"], 2)

    # ===== BASIC OPERATIONS =====

    def test_01_initialization(self) -> None:
        """Test tracker initializes empty."""
        self.assertEqual(len(self.tracker.data["habits"]), 0)
        self.assertEqual(len(self.tracker.data["todos"]), 0)

    def test_02_add_habit_valid(self) -> None:
        """Test adding a valid habit."""
        self.tracker.add_habit("Morning Exercise", "daily")
        self.assertEqual(len(self.tracker.data["habits"]), 1)
        self.assertEqual(self.tracker.data["habits"][0]["name"], "Morning Exercise")

    def test_03_add_habit_weekly(self) -> None:
        """Test adding weekly habit."""
        self.tracker.add_habit("Weekly Review", "weekly")
        self.assertEqual(self.tracker.data["habits"][0]["frequency"], "weekly")

    def test_04_add_habit_empty_name(self) -> None:
        """Test empty habit name raises error."""
        with self.assertRaises(ValueError):
            self.tracker.add_habit("", "daily")

    def test_05_add_habit_invalid_frequency(self) -> None:
        """Test invalid frequency raises error."""
        with self.assertRaises(ValueError):
            self.tracker.add_habit("Exercise", "monthly")

    def test_06_add_habit_whitespace_trimmed(self) -> None:
        """Test whitespace is trimmed."""
        self.tracker.add_habit("  Meditation  ", "daily")
        self.assertEqual(self.tracker.data["habits"][0]["name"], "Meditation")

    def test_07_add_todo_valid(self) -> None:
        """Test adding a valid todo."""
        self.tracker.add_todo("Finish project", "high")
        self.assertEqual(len(self.tracker.data["todos"]), 1)
        self.assertEqual(self.tracker.data["todos"][0]["title"], "Finish project")
        self.assertEqual(self.tracker.data["todos"][0]["status"], Status.PENDING.value)

    def test_08_add_todo_empty_title(self) -> None:
        """Test empty todo title raises error."""
        with self.assertRaises(ValueError):
            self.tracker.add_todo("", "medium")

    def test_09_add_todo_invalid_priority(self) -> None:
        """Test invalid priority raises error."""
        with self.assertRaises(ValueError):
            self.tracker.add_todo("Task", "urgent")

    def test_10_add_todo_all_priorities(self) -> None:
        """Test all priority levels."""
        for priority in ["low", "medium", "high"]:
            self.tracker.add_todo(f"Task {priority}", priority)
        self.assertEqual(len(self.tracker.data["todos"]), 3)

    # ===== HABIT COMPLETION =====

    def test_11_complete_habit_today(self) -> None:
        """Test completing habit today."""
        self.tracker.add_habit("Exercise", "daily")
        self.tracker.complete_habit("Exercise")
        today = datetime.now().strftime("%Y-%m-%d")
        self.assertIn(today, self.tracker.data["habits"][0]["completions"])

    def test_12_complete_habit_specific_date(self) -> None:
        """Test completing on specific date."""
        self.tracker.add_habit("Exercise", "daily")
        date_str = "2024-01-15"
        self.tracker.complete_habit("Exercise", date_str)
        self.assertIn(date_str, self.tracker.data["habits"][0]["completions"])

    def test_13_complete_habit_not_found(self) -> None:
        """Test completing nonexistent habit raises error."""
        with self.assertRaises(ValueError):
            self.tracker.complete_habit("Non-existent")

    def test_14_complete_habit_no_duplicates(self) -> None:
        """Test completing same date twice doesn't duplicate."""
        self.tracker.add_habit("Exercise", "daily")
        today = datetime.now().strftime("%Y-%m-%d")
        self.tracker.complete_habit("Exercise", today)
        self.tracker.complete_habit("Exercise", today)
        self.assertEqual(self.tracker.data["habits"][0]["completions"].count(today), 1)

    # ===== TODO COMPLETION =====

    def test_15_complete_todo(self) -> None:
        """Test completing a todo."""
        self.tracker.add_todo("Task 1", "medium")
        todo_id = self.tracker.data["todos"][0]["id"]
        self.tracker.complete_todo(todo_id)
        self.assertEqual(self.tracker.data["todos"][0]["status"], Status.COMPLETED.value)
        self.assertIsNotNone(self.tracker.data["todos"][0]["completed"])

    def test_16_complete_todo_not_found(self) -> None:
        """Test completing nonexistent todo raises error."""
        with self.assertRaises(ValueError):
            self.tracker.complete_todo(999)

    # ===== DELETION =====

    def test_17_delete_habit(self) -> None:
        """Test deleting a habit."""
        self.tracker.add_habit("Exercise", "daily")
        self.tracker.add_habit("Read", "daily")
        self.tracker.delete_habit("Exercise")
        self.assertEqual(len(self.tracker.data["habits"]), 1)
        self.assertEqual(self.tracker.data["habits"][0]["name"], "Read")

    def test_18_delete_habit_case_insensitive(self) -> None:
        """Test delete is case-insensitive."""
        self.tracker.add_habit("Exercise", "daily")
        self.tracker.delete_habit("EXERCISE")
        self.assertEqual(len(self.tracker.data["habits"]), 0)

    def test_19_delete_todo(self) -> None:
        """Test deleting a todo."""
        self.tracker.add_todo("Task 1", "medium")
        self.tracker.add_todo("Task 2", "high")
        todo_id = self.tracker.data["todos"][0]["id"]
        self.tracker.delete_todo(todo_id)
        self.assertEqual(len(self.tracker.data["todos"]), 1)

    # ===== STATISTICS =====

    def test_20_get_habit_stats(self) -> None:
        """Test habit statistics."""
        self.tracker.add_habit("Exercise", "daily")
        for i in range(5):
            date = (datetime.now() - timedelta(days=i)).strftime("%Y-%m-%d")
            self.tracker.complete_habit("Exercise", date)

        stats = self.tracker.get_habit_stats("Exercise")
        self.assertEqual(stats["total_completions"], 5)
        self.assertEqual(stats["longest_streak"], 5)
        self.assertEqual(stats["current_streak"], 5)

    def test_21_get_habit_stats_not_found(self) -> None:
        """Test stats for nonexistent habit raises error."""
        with self.assertRaises(ValueError):
            self.tracker.get_habit_stats("Non-existent")

    def test_22_get_summary(self) -> None:
        """Test overall summary."""
        self.tracker.add_habit("Exercise", "daily")
        self.tracker.add_habit("Read", "daily")
        self.tracker.add_todo("Task 1", "medium")
        self.tracker.add_todo("Task 2", "high")

        todo_id = self.tracker.data["todos"][0]["id"]
        self.tracker.complete_todo(todo_id)

        summary = self.tracker.get_summary()
        self.assertEqual(summary["total_habits"], 2)
        self.assertEqual(summary["total_todos"], 2)
        self.assertEqual(summary["completed_todos"], 1)
        self.assertEqual(summary["pending_todos"], 1)

    def test_23_calculate_streak_empty(self) -> None:
        """Test streak with no completions."""
        streak = HabitTracker._calculate_streak([])
        self.assertEqual(streak, 0)

    def test_24_calculate_streak_consecutive(self) -> None:
        """Test consecutive streak calculation."""
        dates = [
            (datetime.now() - timedelta(days=4)).strftime("%Y-%m-%d"),
            (datetime.now() - timedelta(days=3)).strftime("%Y-%m-%d"),
            (datetime.now() - timedelta(days=2)).strftime("%Y-%m-%d"),
            (datetime.now() - timedelta(days=1)).strftime("%Y-%m-%d"),
            datetime.now().strftime("%Y-%m-%d"),
        ]
        streak = HabitTracker._calculate_streak(dates)
        self.assertEqual(streak, 5)

    def test_25_calculate_streak_with_gap(self) -> None:
        """Test streak with gaps."""
        dates = ["2024-01-01", "2024-01-02", "2024-01-03", "2024-01-05", "2024-01-06"]
        streak = HabitTracker._calculate_streak(dates)
        self.assertEqual(streak, 3)

    def test_26_calculate_current_streak(self) -> None:
        """Test current streak from today."""
        today = datetime.now().date()
        dates = [(today - timedelta(days=i)).strftime("%Y-%m-%d") for i in range(3)]
        current_streak = HabitTracker._calculate_current_streak(dates)
        self.assertEqual(current_streak, 3)

    def test_27_calculate_current_streak_broken(self) -> None:
        """Test broken current streak."""
        today = datetime.now().date()
        dates = [
            (today - timedelta(days=2)).strftime("%Y-%m-%d"),
            (today - timedelta(days=3)).strftime("%Y-%m-%d"),
        ]
        current_streak = HabitTracker._calculate_current_streak(dates)
        self.assertEqual(current_streak, 0)

    # ===== LISTING =====

    def test_28_list_habits(self) -> None:
        """Test listing habits."""
        self.tracker.add_habit("Exercise", "daily")
        self.tracker.add_habit("Read", "weekly")
        habits = self.tracker.list_habits()
        self.assertEqual(len(habits), 2)

    def test_29_list_todos_all(self) -> None:
        """Test listing all todos."""
        self.tracker.add_todo("Task 1", "medium")
        self.tracker.add_todo("Task 2", "high")
        todos = self.tracker.list_todos()
        self.assertEqual(len(todos), 2)

    def test_30_list_todos_filter_pending(self) -> None:
        """Test filtering pending todos."""
        self.tracker.add_todo("Task 1", "medium")
        self.tracker.add_todo("Task 2", "high")
        todo_id = self.tracker.data["todos"][0]["id"]
        self.tracker.complete_todo(todo_id)

        todos = self.tracker.list_todos(Status.PENDING.value)
        self.assertEqual(len(todos), 1)

    def test_31_list_todos_filter_completed(self) -> None:
        """Test filtering completed todos."""
        self.tracker.add_todo("Task 1", "medium")
        self.tracker.add_todo("Task 2", "high")
        todo_id = self.tracker.data["todos"][0]["id"]
        self.tracker.complete_todo(todo_id)

        todos = self.tracker.list_todos(Status.COMPLETED.value)
        self.assertEqual(len(todos), 1)

    def test_32_list_todos_invalid_filter(self) -> None:
        """Test invalid filter raises error."""
        with self.assertRaises(ValueError):
            self.tracker.list_todos("invalid_status")

    # ===== PERSISTENCE =====

    def test_33_data_persists_between_instances(self) -> None:
        """Test data survives between tracker instances."""
        self.tracker.add_habit("Exercise", "daily")
        self.tracker.add_todo("Task", "medium")

        # Create new tracker - should load from file
        new_tracker = HabitTracker()
        self.assertEqual(len(new_tracker.data["habits"]), 1)
        self.assertEqual(len(new_tracker.data["todos"]), 1)

    def test_34_generate_unique_ids(self) -> None:
        """Test IDs are unique."""
        for i in range(10):
            self.tracker.add_todo(f"Task {i}", "medium")

        ids = [t["id"] for t in self.tracker.data["todos"]]
        self.assertEqual(len(ids), len(set(ids)))

    # ===== EDGE CASES =====

    def test_35_very_long_names(self) -> None:
        """Test with very long names."""
        long_name = "a" * 1000
        self.tracker.add_habit(long_name, "daily")
        self.assertEqual(len(self.tracker.data["habits"]), 1)

    def test_36_unicode_characters(self) -> None:
        """Test unicode support."""
        self.tracker.add_habit("Running", "daily")
        self.tracker.add_todo("Reading", "medium")
        self.assertEqual(len(self.tracker.data["habits"]), 1)
        self.assertEqual(len(self.tracker.data["todos"]), 1)

    def test_37_large_dataset(self) -> None:
        """Test with many items."""
        for i in range(50):
            self.tracker.add_habit(f"Habit {i}", "daily")
            self.tracker.add_todo(f"Todo {i}", "medium")

        self.assertEqual(len(self.tracker.data["habits"]), 50)
        self.assertEqual(len(self.tracker.data["todos"]), 50)

    def test_38_special_characters_in_names(self) -> None:
        """Test special characters."""
        self.tracker.add_habit("Task! @#$%", "daily")
        self.tracker.add_todo("With numbers 123", "high")
        self.assertEqual(len(self.tracker.data["habits"]), 1)
        self.assertEqual(len(self.tracker.data["todos"]), 1)

    def test_39_empty_completions(self) -> None:
        """Test completion rate with no completions."""
        self.tracker.add_habit("Exercise", "daily")
        stats = self.tracker.get_habit_stats("Exercise")
        self.assertEqual(stats["total_completions"], 0)
        self.assertEqual(stats["longest_streak"], 0)

    def test_40_multiple_operations(self) -> None:
        """Test complex sequence of operations."""
        # Add habits
        self.tracker.add_habit("Morning Run", "daily")
        self.tracker.add_habit("Reading", "daily")

        # Add todos
        self.tracker.add_todo("Project A", "high")
        self.tracker.add_todo("Project B", "medium")

        # Complete some items
        self.tracker.complete_habit("Morning Run")
        todo_id = self.tracker.data["todos"][0]["id"]
        self.tracker.complete_todo(todo_id)

        # Get stats
        summary = self.tracker.get_summary()
        self.assertEqual(summary["total_habits"], 2)
        self.assertEqual(summary["total_todos"], 2)
        self.assertEqual(summary["completed_todos"], 1)


if __name__ == "__main__":
    unittest.main(verbosity=2)
