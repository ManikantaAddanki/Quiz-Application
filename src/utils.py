"""
Utility functions for file I/O, validation, searching, and logging.
"""

import json
import logging
import os
from typing import Any, Dict, List, Optional

logger = logging.getLogger("QuizApp")

DEFAULT_QUIZZES_FILE = os.path.join(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data", "quizzes.json"
)
DEFAULT_USERS_FILE = os.path.join(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data", "users.json"
)


def setup_logging(log_level: int = logging.INFO) -> logging.Logger:
    """
    Configures and returns the console logger.
    Logs INFO for standard operations and ERROR for exceptions.
    """
    app_logger = logging.getLogger("QuizApp")
    app_logger.setLevel(log_level)

    # Avoid duplicate handlers if setup_logging is called multiple times
    if not app_logger.handlers:
        console_handler = logging.StreamHandler()
        console_handler.setLevel(log_level)
        formatter = logging.Formatter(
            fmt="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
            datefmt="%Y-%m-%d %H:%M:%S",
        )
        console_handler.setFormatter(formatter)
        app_logger.addHandler(console_handler)

    return app_logger


def ensure_directory_exists(file_path: str) -> None:
    """Ensures that the parent directory of the specified file exists."""
    parent_dir = os.path.dirname(os.path.abspath(file_path))
    if parent_dir and not os.path.exists(parent_dir):
        os.makedirs(parent_dir, exist_ok=True)


def init_json_file_if_missing(file_path: str, default_content: Optional[Dict[str, Any]] = None) -> None:
    """
    Initializes a JSON file with valid empty JSON structure ({}) if it does not exist.
    """
    if default_content is None:
        default_content = {}
    ensure_directory_exists(file_path)
    if not os.path.exists(file_path):
        save_json(file_path, default_content)


def load_json(file_path: str, default: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
    """
    Safely loads JSON data from a file with UTF-8 encoding.
    Gracefully handles FileNotFoundError and json.JSONDecodeError without crashing.
    """
    if default is None:
        default = {}

    if not os.path.exists(file_path):
        logger.info(f"File not found: '{file_path}'. Initializing with default content.")
        init_json_file_if_missing(file_path, default)
        return default.copy()

    try:
        with open(file_path, "r", encoding="utf-8") as f:
            data = json.load(f)
            if not isinstance(data, dict):
                logger.error(f"Unexpected JSON root in '{file_path}'. Expected dict, got {type(data)}.")
                return default.copy()
            return data
    except FileNotFoundError:
        logger.error(f"File not found during read: '{file_path}'. Returning default.")
        return default.copy()
    except json.JSONDecodeError as err:
        logger.error(f"Corrupted JSON file '{file_path}': {err}. Returning default.")
        return default.copy()
    except Exception as err:
        logger.error(f"Unexpected error reading '{file_path}': {err}. Returning default.")
        return default.copy()


def save_json(file_path: str, data: Dict[str, Any]) -> bool:
    """
    Saves dictionary data to a JSON file with UTF-8 encoding.
    Returns True if successful, False otherwise.
    """
    ensure_directory_exists(file_path)
    try:
        with open(file_path, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
        return True
    except Exception as err:
        logger.error(f"Failed to save JSON to '{file_path}': {err}")
        return False


def validate_non_empty_string(value: str, field_name: str = "Input") -> str:
    """
    Validates that a string is non-empty after stripping leading and trailing whitespace.
    Raises ValueError if blank or whitespace-only.
    """
    if value is None:
        raise ValueError(f"{field_name} cannot be None.")
    cleaned = value.strip()
    if not cleaned:
        raise ValueError(f"{field_name} cannot be empty or whitespace only.")
    return cleaned


def search_quizzes(quizzes: Dict[str, Any], keyword: str) -> List[Dict[str, Any]]:
    """
    Performs a case-insensitive linear search across quiz titles and question content
    (including question text and options).
    Returns a list of matching quiz dictionaries.
    """
    cleaned_keyword = validate_non_empty_string(keyword, "Search keyword").lower()
    matches = []

    for quiz_id, quiz_data in quizzes.items():
        title = quiz_data.get("title", "")
        # Check title
        if cleaned_keyword in title.lower():
            matches.append(quiz_data)
            continue

        # Check question content & options
        matched_in_content = False
        for q in quiz_data.get("questions", []):
            question_text = q.get("question", "")
            if cleaned_keyword in question_text.lower():
                matched_in_content = True
                break
            for opt in q.get("options", []):
                if cleaned_keyword in str(opt).lower():
                    matched_in_content = True
                    break
            if matched_in_content:
                break

        if matched_in_content:
            matches.append(quiz_data)

    return matches
