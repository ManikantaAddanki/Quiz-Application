"""
Program entry point and interactive console menu loop for the Quiz Application.
"""

import os
import sys
from typing import Dict, List, Optional

# Add the project root to the sys.path so modules under src can be imported directly
current_dir = os.path.dirname(os.path.abspath(__file__))
project_root = os.path.dirname(current_dir)
if project_root not in sys.path:
    sys.path.insert(0, project_root)

from src.quiz import Quiz
from src.user import User
from src.utils import (
    DEFAULT_QUIZZES_FILE,
    DEFAULT_USERS_FILE,
    init_json_file_if_missing,
    load_json,
    save_json,
    search_quizzes,
    setup_logging,
    validate_non_empty_string,
)


class QuizApp:
    """
    Console-based Quiz Management and Assessment System.
    Handles user navigation, quiz authoring, execution, scoring,
    searching, and persistent data synchronization.
    """

    def __init__(
        self,
        quizzes_file: str = DEFAULT_QUIZZES_FILE,
        users_file: str = DEFAULT_USERS_FILE,
    ) -> None:
        self.quizzes_file = quizzes_file
        self.users_file = users_file
        self.logger = setup_logging()
        self.quizzes: Dict[str, Quiz] = {}
        self.users: Dict[str, User] = {}
        self.load_all_data()

    def load_all_data(self) -> None:
        """Initializes storage files if missing and loads quizzes and users into memory."""
        try:
            init_json_file_if_missing(self.quizzes_file, {})
            init_json_file_if_missing(self.users_file, {})

            raw_quizzes = load_json(self.quizzes_file, {})
            self.quizzes = {}
            for title_key, q_data in raw_quizzes.items():
                try:
                    self.quizzes[title_key] = Quiz.from_dict(q_data)
                except Exception as err:
                    self.logger.error(f"Error parsing quiz '{title_key}': {err}")

            raw_users = load_json(self.users_file, {})
            self.users = {}
            for uname, u_data in raw_users.items():
                try:
                    self.users[uname] = User.from_dict(u_data)
                except Exception as err:
                    self.logger.error(f"Error parsing user '{uname}': {err}")

            self.logger.info(
                f"Loaded {len(self.quizzes)} quiz(zes) and {len(self.users)} user(s)."
            )
        except Exception as err:
            self.logger.error(f"Unexpected error initializing data: {err}")

    def save_quizzes(self) -> None:
        """Saves in-memory quizzes dictionary to quizzes.json."""
        data = {k: q.to_dict() for k, q in self.quizzes.items()}
        save_json(self.quizzes_file, data)

    def save_users(self) -> None:
        """Saves in-memory users dictionary to users.json."""
        data = {k: u.to_dict() for k, u in self.users.items()}
        save_json(self.users_file, data)

    def is_title_duplicate(self, title: str) -> bool:
        """Checks if a quiz with the same title already exists (case-insensitive)."""
        normalized = title.strip().lower()
        return any(q_title.lower() == normalized for q_title in self.quizzes.keys())

    def get_or_create_user(self, username: str) -> Optional[User]:
        """
        Retrieves an existing user (authenticating with password if set)
        or registers a new user with an optional password.
        """
        cleaned_username = validate_non_empty_string(username, "Username")
        if cleaned_username in self.users:
            user = self.users[cleaned_username]
            if user.password_hash:
                password = input("Enter password: ")
                if not user.verify_password(password):
                    print("Error: Invalid password.")
                    self.logger.error(f"Failed login attempt for user '{cleaned_username}'.")
                    return None
            return user

        # New user creation
        print(f"Creating new user profile for '{cleaned_username}'.")
        password = input("Set a password (leave blank for none): ").strip()
        new_user = User(username=cleaned_username)
        if password:
            new_user.set_password(password)
        self.users[cleaned_username] = new_user
        self.save_users()
        self.logger.info(f"Registered new user '{cleaned_username}'.")
        return new_user

    # -------------------------------------------------------------
    # Menu Option 1: Create Quiz
    # -------------------------------------------------------------
    def create_quiz_flow(self) -> None:
        """Prompts for quiz title, questions, options, and correct answers."""
        print("\n--- Create a New Quiz ---")
        try:
            raw_title = input("Enter Quiz Title: ")
            title = validate_non_empty_string(raw_title, "Quiz title")
        except ValueError as err:
            print(f"Error: {err}")
            self.logger.error(f"Validation failed for quiz title: {err}")
            return

        if self.is_title_duplicate(title):
            print("Error: A quiz with this title already exists. Please choose a unique title.")
            self.logger.error(f"Attempted to create duplicate quiz title: '{title}'.")
            return

        quiz = Quiz(title=title)

        while True:
            try:
                num_q_input = input("How many questions would you like to add? (Minimum 1): ")
                num_questions = int(num_q_input.strip())
                if num_questions < 1:
                    print("Please add at least 1 question.")
                    continue
                break
            except ValueError:
                print("Invalid input. Please enter a valid positive integer.")

        for i in range(1, num_questions + 1):
            print(f"\nSetting up Question {i}/{num_questions}:")
            while True:
                q_text = input("Enter question text: ")
                try:
                    clean_q_text = validate_non_empty_string(q_text, "Question text")
                    break
                except ValueError as err:
                    print(f"Error: {err}")

            options: List[str] = []
            while True:
                try:
                    num_opts_input = input("How many options for this question? (2 to 6): ")
                    num_opts = int(num_opts_input.strip())
                    if 2 <= num_opts <= 6:
                        break
                    print("Number of options must be between 2 and 6.")
                except ValueError:
                    print("Invalid input. Enter an integer between 2 and 6.")

            for opt_idx in range(1, num_opts + 1):
                while True:
                    opt_val = input(f"  Option {opt_idx}: ")
                    try:
                        clean_opt = validate_non_empty_string(opt_val, f"Option {opt_idx}")
                        options.append(clean_opt)
                        break
                    except ValueError as err:
                        print(f"  Error: {err}")

            while True:
                try:
                    ans_input = input(f"Enter correct option number (1-{num_opts}): ")
                    ans_idx = int(ans_input.strip())
                    quiz.add_question(clean_q_text, options, ans_idx)
                    break
                except ValueError as err:
                    print(f"Error: {err}")

        # Persist immediately
        self.quizzes[quiz.title] = quiz
        self.save_quizzes()
        self.logger.info(f"Quiz '{quiz.title}' created with {len(quiz.questions)} questions.")
        print("Quiz created successfully")

    # -------------------------------------------------------------
    # Menu Option 2: Take Quiz
    # -------------------------------------------------------------
    def take_quiz_flow(self) -> None:
        """Presents quiz selection, question progression, and records scores."""
        print("\n--- Take a Quiz ---")
        if not self.quizzes:
            print("No quizzes currently available. Please create one first.")
            return

        quiz_list = list(self.quizzes.values())
        for idx, q in enumerate(quiz_list, start=1):
            print(f"{idx}. {q.title} ({len(q.questions)} questions, Avg Rating: {q.average_rating()}/5.0)")

        while True:
            choice = input(f"Select a quiz to take (1-{len(quiz_list)}) or '0' to cancel: ").strip()
            if choice == "0":
                return
            try:
                selected_idx = int(choice)
                if 1 <= selected_idx <= len(quiz_list):
                    selected_quiz = quiz_list[selected_idx - 1]
                    break
                print("Selection out of range.")
            except ValueError:
                print("Invalid input. Please enter a valid number.")

        if not selected_quiz.questions:
            print("This quiz has no questions.")
            return

        # Authenticate / Identify User for score recording
        raw_username = input("Enter your username to record your score: ")
        try:
            username = validate_non_empty_string(raw_username, "Username")
        except ValueError as err:
            print(f"Error: {err}")
            return

        user = self.get_or_create_user(username)
        if not user:
            return

        print(f"\nStarting Quiz: '{selected_quiz.title}'")
        print("=" * 45)
        user_answers: List[int] = []

        for q_idx, q in enumerate(selected_quiz.questions, start=1):
            print(f"\nQuestion {q_idx}/{len(selected_quiz.questions)}: {q['question']}")
            for opt_idx, opt in enumerate(q["options"], start=1):
                print(f"  {opt_idx}. {opt}")

            while True:
                ans_str = input(f"Your answer (1-{len(q['options'])}): ").strip()
                try:
                    user_choice = int(ans_str)
                    if 1 <= user_choice <= len(q["options"]):
                        user_answers.append(user_choice)
                        break
                    print(f"Answer must be between 1 and {len(q['options'])}.")
                except ValueError:
                    print("Invalid input. Please enter a number corresponding to your option.")

        score = selected_quiz.calculate_score(user_answers)
        user.record_score(selected_quiz.title, score)
        self.save_users()
        self.logger.info(
            f"User '{user.username}' completed quiz '{selected_quiz.title}' with score {score}/{len(selected_quiz.questions)}."
        )
        print(f"Quiz completed, score: {score}")

    # -------------------------------------------------------------
    # Menu Option 3: View All Quizzes
    # -------------------------------------------------------------
    def view_all_quizzes_flow(self) -> None:
        """Displays all stored quizzes with metadata, ratings, and comments."""
        print("\n--- All Available Quizzes ---")
        if not self.quizzes:
            print("No quizzes available.")
            return

        for idx, (title, q) in enumerate(self.quizzes.items(), start=1):
            print(f"\n{idx}. Title: {q.title}")
            print(f"   Questions count: {len(q.questions)}")
            print(f"   Average rating : {q.average_rating()}/5.0 ({len(q.ratings)} ratings)")
            if q.comments:
                print("   Comments:")
                for c in q.comments:
                    print(f"     - \"{c}\"")
            else:
                print("   Comments: (No comments yet)")

    # -------------------------------------------------------------
    # Menu Option 4: Search Quizzes
    # -------------------------------------------------------------
    def search_quizzes_flow(self) -> None:
        """Prompts for keyword and performs linear case-insensitive search."""
        print("\n--- Search Quizzes ---")
        raw_keyword = input("Enter topic or keyword to search: ")
        try:
            keyword = validate_non_empty_string(raw_keyword, "Search query")
        except ValueError as err:
            print(f"Error: {err}")
            return

        quizzes_dict = {title: q.to_dict() for title, q in self.quizzes.items()}
        matches = search_quizzes(quizzes_dict, keyword)

        if not matches:
            print(f"No quizzes matched the keyword '{keyword}'.")
            return

        print(f"\nFound {len(matches)} matching quiz(zes):")
        for idx, m in enumerate(matches, start=1):
            ratings = m.get("ratings", [])
            avg_rating = round(sum(ratings) / len(ratings), 2) if ratings else 0.0
            print(f"{idx}. {m.get('title')}")
            print(f"   Questions: {len(m.get('questions', []))} | Avg Rating: {avg_rating}/5.0")

    # -------------------------------------------------------------
    # Menu Option 5: Rate & Comment on a Quiz
    # -------------------------------------------------------------
    def rate_and_comment_flow(self) -> None:
        """Allows users to submit numeric ratings and text feedback for a quiz."""
        print("\n--- Rate & Comment on a Quiz ---")
        if not self.quizzes:
            print("No quizzes available to rate.")
            return

        quiz_list = list(self.quizzes.values())
        for idx, q in enumerate(quiz_list, start=1):
            print(f"{idx}. {q.title} (Avg: {q.average_rating()}/5.0)")

        while True:
            choice = input(f"Select a quiz to rate (1-{len(quiz_list)}) or '0' to cancel: ").strip()
            if choice == "0":
                return
            try:
                selected_idx = int(choice)
                if 1 <= selected_idx <= len(quiz_list):
                    selected_quiz = quiz_list[selected_idx - 1]
                    break
                print("Selection out of range.")
            except ValueError:
                print("Invalid input. Enter a valid integer.")

        # Numeric rating (1-5)
        while True:
            rating_input = input("Enter your rating (1-5): ").strip()
            try:
                rating_val = float(rating_input)
                selected_quiz.add_rating(rating_val)
                break
            except ValueError as err:
                print(f"Error: {err}")

        # Text comment
        while True:
            comment_input = input("Enter your comment/feedback: ")
            try:
                selected_quiz.add_comment(comment_input)
                break
            except ValueError as err:
                print(f"Error: {err}")

        self.save_quizzes()
        self.logger.info(f"Feedback added to quiz '{selected_quiz.title}'.")
        print("Thank you! Your rating and comment have been recorded.")

    # -------------------------------------------------------------
    # Main Interactive Menu Loop
    # -------------------------------------------------------------
    def run(self) -> None:
        """Main console application menu loop."""
        self.logger.info("Quiz application started.")
        while True:
            print("\n" + "=" * 40)
            print("        QUIZ APPLICATION MENU        ")
            print("=" * 40)
            print("1. Create Quiz")
            print("2. Take Quiz")
            print("3. View All Quizzes")
            print("4. Search Quizzes")
            print("5. Rate & Comment on a Quiz")
            print("6. Exit")
            print("=" * 40)

            choice = input("Enter your choice (1-6): ").strip()

            if choice == "1":
                self.create_quiz_flow()
            elif choice == "2":
                self.take_quiz_flow()
            elif choice == "3":
                self.view_all_quizzes_flow()
            elif choice == "4":
                self.search_quizzes_flow()
            elif choice == "5":
                self.rate_and_comment_flow()
            elif choice == "6":
                print("Goodbye")
                self.logger.info("Quiz application exited normally.")
                break
            else:
                print("Invalid choice. Please enter a number between 1 and 6.")


def main() -> None:
    """Application entry point."""
    app = QuizApp()
    app.run()


if __name__ == "__main__":
    main()
