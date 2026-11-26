"""
Unit tests for utility functions, file persistence, search, and validation.
"""

import json
import os
import shutil
import tempfile
import unittest
from src.main import QuizApp
from src.quiz import Quiz
from src.utils import (
    init_json_file_if_missing,
    load_json,
    save_json,
    search_quizzes,
    validate_non_empty_string,
)


class TestUtils(unittest.TestCase):
    """Test suite for File I/O, search, validation, and isolated QuizApp workflows."""

    def setUp(self) -> None:
        # Create a temporary directory for isolated test files
        self.test_dir = tempfile.mkdtemp()
        self.test_quizzes_file = os.path.join(self.test_dir, "test_quizzes.json")
        self.test_users_file = os.path.join(self.test_dir, "test_users.json")

    def tearDown(self) -> None:
        # Remove the temporary test directory completely
        shutil.rmtree(self.test_dir, ignore_errors=True)

    def test_validate_non_empty_string(self) -> None:
        """Verify string stripping and empty rejection."""
        self.assertEqual(validate_non_empty_string("  hello  "), "hello")
        with self.assertRaises(ValueError):
            validate_non_empty_string("")
        with self.assertRaises(ValueError):
            validate_non_empty_string("    ")
        with self.assertRaises(ValueError):
            validate_non_empty_string(None)

    def test_save_and_load_json(self) -> None:
        """Verify normal file save and load cycle."""
        sample_data = {"key1": "value1", "numbers": [1, 2, 3]}
        saved = save_json(self.test_quizzes_file, sample_data)
        self.assertTrue(saved)

        loaded = load_json(self.test_quizzes_file)
        self.assertEqual(loaded, sample_data)

    def test_load_json_missing_file_creates_default(self) -> None:
        """Verify load_json initializes missing file with default structure gracefully."""
        missing_file = os.path.join(self.test_dir, "sub", "missing.json")
        data = load_json(missing_file, default={})
        self.assertEqual(data, {})
        self.assertTrue(os.path.exists(missing_file))

    def test_load_json_corrupted_file(self) -> None:
        """Verify load_json handles JSONDecodeError gracefully without crashing."""
        corrupted_file = os.path.join(self.test_dir, "corrupted.json")
        with open(corrupted_file, "w", encoding="utf-8") as f:
            f.write("NOT_A_VALID_JSON{:::}")

        data = load_json(corrupted_file, default={"fallback": True})
        self.assertEqual(data, {"fallback": True})

    def test_search_quizzes(self) -> None:
        """Verify case-insensitive search by title, question text, and options."""
        sample_quizzes = {
            "History": {
                "title": "World History",
                "questions": [
                    {
                        "question": "Who was Napoleon?",
                        "options": ["French Emperor", "Roman General"],
                        "answer": 1,
                    }
                ],
            },
            "Science": {
                "title": "Physics Fundamentals",
                "questions": [
                    {
                        "question": "What is the speed of light?",
                        "options": ["300,000 km/s", "150,000 km/s"],
                        "answer": 1,
                    }
                ],
            },
        }

        # Match in title
        res = search_quizzes(sample_quizzes, "history")
        self.assertEqual(len(res), 1)
        self.assertEqual(res[0]["title"], "World History")

        # Match in question text
        res = search_quizzes(sample_quizzes, "napoleon")
        self.assertEqual(len(res), 1)
        self.assertEqual(res[0]["title"], "World History")

        # Match in option text
        res = search_quizzes(sample_quizzes, "300,000")
        self.assertEqual(len(res), 1)
        self.assertEqual(res[0]["title"], "Physics Fundamentals")

        # No match
        res = search_quizzes(sample_quizzes, "Quantum")
        self.assertEqual(len(res), 0)

        # Empty keyword rejection
        with self.assertRaises(ValueError):
            search_quizzes(sample_quizzes, "   ")

    def test_quiz_app_duplicate_title_detection(self) -> None:
        """Verify that QuizApp detects existing titles case-insensitively."""
        app = QuizApp(quizzes_file=self.test_quizzes_file, users_file=self.test_users_file)
        app.quizzes["Biology Basics"] = Quiz(title="Biology Basics")

        self.assertTrue(app.is_title_duplicate("Biology Basics"))
        self.assertTrue(app.is_title_duplicate("biology basics"))
        self.assertTrue(app.is_title_duplicate("  BIOLOGY BASICS  "))
        self.assertFalse(app.is_title_duplicate("Chemistry Basics"))

    def test_quiz_app_save_and_reload(self) -> None:
        """Verify QuizApp correctly persists and reloads data in isolated test files."""
        app = QuizApp(quizzes_file=self.test_quizzes_file, users_file=self.test_users_file)
        quiz = Quiz(title="Astronomy")
        quiz.add_question("Earth is the ___ planet from Sun?", ["1st", "2nd", "3rd"], 3)
        app.quizzes[quiz.title] = quiz
        app.save_quizzes()

        # Reload with a fresh app instance
        fresh_app = QuizApp(quizzes_file=self.test_quizzes_file, users_file=self.test_users_file)
        self.assertIn("Astronomy", fresh_app.quizzes)
        loaded_quiz = fresh_app.quizzes["Astronomy"]
        self.assertEqual(len(loaded_quiz.questions), 1)
        self.assertEqual(loaded_quiz.questions[0]["answer"], 3)


if __name__ == "__main__":
    unittest.main()
