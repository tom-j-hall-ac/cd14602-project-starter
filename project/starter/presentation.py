"""Terminal presentation and styling for Flashcard Quizzer.

Handles terminal output, user input, and interprets config-driven
ANSI styling from configuration.
"""

import os
import sys

from config import AppConfig
from models import Flashcard, QuizResult
from utils.file_handler import strip_ansi_codes


class TerminalPresenter:
    """Presents quiz interface and results to terminal.

    Uses config-driven ANSI styling for colors and formatting.
    """

    def __init__(self, config: AppConfig) -> None:
        """Initialize presenter with configuration."""
        self.config = config

    def display_card(
        self, card: Flashcard, card_number: int = 0, total_cards: int = 0
    ) -> None:
        """Display a flashcard to the user."""
        if card_number > 0 and total_cards > 0:
            self._print_styled(f"Card {card_number}/{total_cards}", "header")
        self._print_styled(card.definition, "prompt")

    def display_term(
        self, card: Flashcard, card_number: int = 0, total_cards: int = 0
    ) -> None:
        """Display term (acronym) for reverse quiz mode."""
        if card_number > 0 and total_cards > 0:
            self._print_styled(f"Card {card_number}/{total_cards}", "header")
        self._print_styled(card.term, "prompt")

    def get_user_input(self, prompt: str = "") -> str:
        """Read user input from terminal (handles EOF)."""
        try:
            if prompt:
                self._print_styled(prompt, "prompt", end="")
            return input().strip()
        except EOFError:
            return ""

    def display_result(self, result: QuizResult) -> None:
        """Display quiz results summary."""
        accuracy = (result.score / result.total * 100) if result.total else 0
        summary = (
            f"\n{'='*50}\nQuiz Complete!\n"
            f"Score: {result.score}/{result.total} ({accuracy:.1f}%)\n"
            f"Time: {result.duration_seconds:.1f}s\n{'='*50}\n"
        )
        self._print_styled(summary, "header")
        if result.missed_cards:
            self._print_styled("\nMissed Cards:", "header")
            for card in result.missed_cards:
                self._print_styled(f"  • {card.term}: {card.definition}", "incorrect")

    def display_message(self, message: str, style_key: str = "prompt") -> None:
        """Display a styled message."""
        self._print_styled(message, style_key)

    def display_error(self, error_message: str) -> None:
        """Display an error message."""
        self._print_styled(f"Error: {error_message}", "incorrect")

    def _apply_style(self, text: str, style_key: str) -> str:
        """Apply ANSI styling to text, stripping embedded codes first.

        Removes any ANSI escape sequences from the input text to prevent
        injection attacks when displaying untrusted data from JSON files.
        """
        sanitized_text = strip_ansi_codes(text)
        try:
            style = self.config.get_style(style_key)
            reset = self.config.get_style("reset")
            return f"{style}{sanitized_text}{reset}"
        except KeyError:
            return sanitized_text

    def _print_styled(
        self, text: str, style_key: str = "prompt", end: str = "\n", file=None
    ) -> None:
        """Print styled text to terminal."""
        if file is None:
            file = sys.stdout
        styled_text = self._apply_style(text, style_key)
        print(styled_text, end=end, file=file)

    def clear_screen(self) -> None:
        """Clear terminal screen."""
        try:
            os.system("cls" if os.name == "nt" else "clear")
        except Exception:
            pass

    def prompt_yes_no(self, question: str) -> bool:
        """Prompt user for yes/no response."""
        while True:
            response = self.get_user_input(f"{question} (y/n): ").lower()
            if response in ("y", "yes"):
                return True
            if response in ("n", "no"):
                return False
            self.display_error("Please enter 'y' or 'n'")
