"""
User class, password hashing, and score tracking.
"""

import hashlib
from typing import Any, Dict, Optional, Union
from src.utils import validate_non_empty_string


class User:
    """
    Represents an application user with secure SHA-256 password hashing
    and quiz score tracking.
    """

    def __init__(
        self,
        username: str,
        password_hash: str = "",
        scores: Optional[Dict[str, Union[int, float]]] = None,
    ) -> None:
        self.username = validate_non_empty_string(username, "Username")
        self.password_hash = password_hash
        self.scores: Dict[str, Union[int, float]] = dict(scores) if scores else {}

    def set_password(self, password: str) -> None:
        """
        Hashes the provided plain text password using SHA-256 and stores it.
        :raises ValueError: If password is empty or whitespace-only.
        """
        clean_pass = validate_non_empty_string(password, "Password")
        self.password_hash = hashlib.sha256(clean_pass.encode("utf-8")).hexdigest()

    def verify_password(self, password: str) -> bool:
        """
        Verifies if the provided plain text password matches the stored SHA-256 hash.
        """
        if not self.password_hash:
            return False
        clean_pass = password.strip()
        computed = hashlib.sha256(clean_pass.encode("utf-8")).hexdigest()
        return computed == self.password_hash

    def record_score(self, quiz_title: str, score: Union[int, float]) -> None:
        """
        Records or updates a user's score for a specific quiz.
        """
        clean_title = validate_non_empty_string(quiz_title, "Quiz title")
        self.scores[clean_title] = score

    def to_dict(self) -> Dict[str, Any]:
        """Serializes the User object into a dictionary for JSON persistence."""
        return {
            "username": self.username,
            "password_hash": self.password_hash,
            "scores": self.scores,
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "User":
        """Deserializes a dictionary into a User object."""
        if not isinstance(data, dict):
            raise ValueError("User data must be a dictionary.")
        return cls(
            username=data.get("username", ""),
            password_hash=data.get("password_hash", ""),
            scores=data.get("scores", {}),
        )
