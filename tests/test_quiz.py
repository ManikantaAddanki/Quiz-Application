"""
Unit tests for Quiz class and operations.
"""

import unittest
from src.quiz import Quiz


class TestQuiz(unittest.TestCase):
    """Test suite for Quiz model and business logic."""

    def setUp(self) -> None:
        self.quiz = Quiz(title="Python Basics")

    def test_quiz_initialization(self) -> None:
        """Verify proper default state initialization."""
        self.assertEqual(self.quiz.title, "Python Basics")
        self.assertEqual(self.quiz.questions, [])
        self.assertEqual(self.quiz.ratings, [])
        self.assertEqual(self.quiz.comments, [])
        self.assertEqual(self.quiz.average_rating(), 0.0)

    def test_quiz_initialization_invalid_title(self) -> None:
        """Quiz creation should fail with empty or whitespace-only title."""
        with self.assertRaises(ValueError):
            Quiz(title="")
        with self.assertRaises(ValueError):
            Quiz(title="   ")

    def test_add_valid_question(self) -> None:
        """Verify adding a properly formed multiple-choice question."""
        self.quiz.add_question(
            question_text="What is the output of print(2 ** 3)?",
            options=["6", "8", "9", "5"],
            correct_answer=2,
        )
        self.assertEqual(len(self.quiz.questions), 1)
        q = self.quiz.questions[0]
        self.assertEqual(q["question"], "What is the output of print(2 ** 3)?")
        self.assertEqual(len(q["options"]), 4)
        self.assertEqual(q["answer"], 2)

    def test_add_question_invalid_inputs(self) -> None:
        """Verify rejection of empty text, insufficient options, or out-of-range answers."""
        # Empty question text
        with self.assertRaises(ValueError):
            self.quiz.add_question("", ["A", "B"], 1)

        # Fewer than 2 options
        with self.assertRaises(ValueError):
            self.quiz.add_question("Is Python good?", ["Yes"], 1)

        # Blank option string
        with self.assertRaises(ValueError):
            self.quiz.add_question("Question?", ["Valid", "  "], 1)

        # Correct answer index out of bounds (< 1 or > len(options))
        with self.assertRaises(ValueError):
            self.quiz.add_question("Question?", ["A", "B"], 0)
        with self.assertRaises(ValueError):
            self.quiz.add_question("Question?", ["A", "B"], 3)

        # Non-integer answer
        with self.assertRaises(ValueError):
            self.quiz.add_question("Question?", ["A", "B"], "invalid")

    def test_calculate_score(self) -> None:
        """Verify score computation for full, partial, and zero correct answers."""
        self.quiz.add_question("Q1", ["A", "B"], 1)
        self.quiz.add_question("Q2", ["C", "D"], 2)
        self.quiz.add_question("Q3", ["E", "F"], 1)

        # Full score
        self.assertEqual(self.quiz.calculate_score([1, 2, 1]), 3)

        # Partial score
        self.assertEqual(self.quiz.calculate_score([1, 1, 1]), 2)

        # Zero score
        self.assertEqual(self.quiz.calculate_score([2, 1, 2]), 0)

        # Incomplete answers
        self.assertEqual(self.quiz.calculate_score([1]), 1)

        # Invalid/non-integer answer inputs
        self.assertEqual(self.quiz.calculate_score(["xyz", None, 1]), 1)

    def test_add_rating_and_average(self) -> None:
        """Verify rating bounds and average computation."""
        self.quiz.add_rating(5)
        self.quiz.add_rating(4)
        self.quiz.add_rating(4.5)
        self.assertEqual(self.quiz.average_rating(), 4.5)

    def test_add_invalid_rating(self) -> None:
        """Verify rejection of ratings outside [1, 5] and non-numeric values."""
        with self.assertRaises(ValueError):
            self.quiz.add_rating(0)
        with self.assertRaises(ValueError):
            self.quiz.add_rating(5.5)
        with self.assertRaises(ValueError):
            self.quiz.add_rating("bad_rating")

    def test_add_comment(self) -> None:
        """Verify adding comments and rejecting blank comments."""
        self.quiz.add_comment("Excellent quiz!")
        self.assertIn("Excellent quiz!", self.quiz.comments)

        with self.assertRaises(ValueError):
            self.quiz.add_comment("")
        with self.assertRaises(ValueError):
            self.quiz.add_comment("   ")

    def test_serialization(self) -> None:
        """Verify to_dict and from_dict consistency."""
        self.quiz.add_question("Q1", ["A", "B"], 1)
        self.quiz.add_rating(5)
        self.quiz.add_comment("Nice!")

        data = self.quiz.to_dict()
        reconstructed = Quiz.from_dict(data)

        self.assertEqual(reconstructed.title, self.quiz.title)
        self.assertEqual(reconstructed.questions, self.quiz.questions)
        self.assertEqual(reconstructed.ratings, self.quiz.ratings)
        self.assertEqual(reconstructed.comments, self.quiz.comments)


if __name__ == "__main__":
    unittest.main()
