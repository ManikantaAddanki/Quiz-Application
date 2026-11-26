"""
Unit tests for User class, hashing, and score tracking.
"""

import unittest
from src.user import User


class TestUser(unittest.TestCase):
    """Test suite for User model and authentication logic."""

    def setUp(self) -> None:
        self.user = User(username="alice")

    def test_user_initialization(self) -> None:
        """Verify proper user defaults."""
        self.assertEqual(self.user.username, "alice")
        self.assertEqual(self.user.password_hash, "")
        self.assertEqual(self.user.scores, {})

    def test_invalid_username(self) -> None:
        """Rejects empty or whitespace usernames."""
        with self.assertRaises(ValueError):
            User(username="")
        with self.assertRaises(ValueError):
            User(username="   ")

    def test_password_hashing_and_verification(self) -> None:
        """Verify SHA-256 password setting and verification."""
        self.user.set_password("Secret123")
        self.assertTrue(len(self.user.password_hash) == 64)  # SHA-256 produces 64-char hex
        self.assertTrue(self.user.verify_password("Secret123"))
        self.assertFalse(self.user.verify_password("WrongPassword"))
        self.assertFalse(self.user.verify_password("secret123"))  # Case-sensitive

    def test_set_empty_password(self) -> None:
        """Password cannot be blank."""
        with self.assertRaises(ValueError):
            self.user.set_password("")
        with self.assertRaises(ValueError):
            self.user.set_password("   ")

    def test_record_score(self) -> None:
        """Verify recording and updating quiz scores."""
        self.user.record_score("Python Basics", 5)
        self.assertEqual(self.user.scores["Python Basics"], 5)

        # Update score
        self.user.record_score("Python Basics", 6)
        self.assertEqual(self.user.scores["Python Basics"], 6)

        # Record another quiz
        self.user.record_score("Data Structures", 4)
        self.assertEqual(len(self.user.scores), 2)

    def test_serialization(self) -> None:
        """Verify to_dict and from_dict consistency."""
        self.user.set_password("secure_pass")
        self.user.record_score("Math 101", 10)

        data = self.user.to_dict()
        reconstructed = User.from_dict(data)

        self.assertEqual(reconstructed.username, self.user.username)
        self.assertEqual(reconstructed.password_hash, self.user.password_hash)
        self.assertEqual(reconstructed.scores, self.user.scores)
        self.assertTrue(reconstructed.verify_password("secure_pass"))


if __name__ == "__main__":
    unittest.main()
