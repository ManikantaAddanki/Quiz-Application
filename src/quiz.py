"""
Quiz class, data structures, and quiz operations.
"""

from typing import Any, Dict, List, Optional, Union
from src.utils import validate_non_empty_string


class Quiz:
    """
    Represents a multiple-choice quiz with questions, ratings, and comments.
    Encapsulates quiz manipulation, scoring, and reviews.
    """

    def __init__(
        self,
        title: str,
        questions: Optional[List[Dict[str, Any]]] = None,
        ratings: Optional[List[Union[int, float]]] = None,
        comments: Optional[List[str]] = None,
    ) -> None:
        self.title = validate_non_empty_string(title, "Quiz title")
        self.questions: List[Dict[str, Any]] = list(questions) if questions else []
        self.ratings: List[Union[int, float]] = list(ratings) if ratings else []
        self.comments: List[str] = list(comments) if comments else []

    def add_question(
        self,
        question_text: str,
        options: List[str],
        correct_answer: Union[int, str],
    ) -> None:
        """
        Adds a new multiple-choice question to the quiz.

        :param question_text: The question string.
        :param options: A list of at least two choice strings.
        :param correct_answer: The 1-based index (int or str) of the correct option.
        :raises ValueError: If input strings are blank, options < 2, or answer index is invalid.
        """
        clean_text = validate_non_empty_string(question_text, "Question text")

        if not isinstance(options, list) or len(options) < 2:
            raise ValueError("A question must have at least 2 options.")

        cleaned_options = [
            validate_non_empty_string(opt, f"Option {idx + 1}")
            for idx, opt in enumerate(options)
        ]

        try:
            ans_index = int(correct_answer)
        except (ValueError, TypeError):
            raise ValueError("Correct answer must be a valid integer index representing the option.")

        if ans_index < 1 or ans_index > len(cleaned_options):
            raise ValueError(
                f"Correct answer index must be between 1 and {len(cleaned_options)}."
            )

        self.questions.append(
            {
                "question": clean_text,
                "options": cleaned_options,
                "answer": ans_index,
            }
        )

    def calculate_score(self, user_answers: List[Any]) -> int:
        """
        Compares provided answers against correct answers.
        Returns the number of correctly answered questions.
        """
        score = 0
        for idx, q in enumerate(self.questions):
            if idx < len(user_answers):
                try:
                    user_ans = int(user_answers[idx])
                    if user_ans == int(q["answer"]):
                        score += 1
                except (ValueError, TypeError):
                    continue
        return score

    def add_rating(self, rating: Union[int, float]) -> None:
        """
        Adds a numeric rating between 1 and 5 (inclusive).
        :raises ValueError: If the rating is non-numeric or out of range.
        """
        try:
            numeric_val = float(rating)
        except (ValueError, TypeError):
            raise ValueError("Rating must be a numeric value.")

        if not (1.0 <= numeric_val <= 5.0):
            raise ValueError("Rating must be between 1 and 5.")

        self.ratings.append(numeric_val)

    def add_comment(self, comment: str) -> None:
        """
        Adds a text comment to the quiz.
        :raises ValueError: If comment is blank or whitespace-only.
        """
        clean_comment = validate_non_empty_string(comment, "Comment")
        self.comments.append(clean_comment)

    def average_rating(self) -> float:
        """
        Returns the average rating rounded to 2 decimal places,
        or 0.0 if no ratings exist.
        """
        if not self.ratings:
            return 0.0
        return round(sum(self.ratings) / len(self.ratings), 2)

    def to_dict(self) -> Dict[str, Any]:
        """Serializes the Quiz object into a dictionary for JSON storage."""
        return {
            "title": self.title,
            "questions": self.questions,
            "ratings": self.ratings,
            "comments": self.comments,
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "Quiz":
        """Deserializes a dictionary into a Quiz object."""
        if not isinstance(data, dict):
            raise ValueError("Quiz data must be a dictionary.")
        return cls(
            title=data.get("title", ""),
            questions=data.get("questions", []),
            ratings=data.get("ratings", []),
            comments=data.get("comments", []),
        )
