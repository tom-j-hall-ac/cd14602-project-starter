"""Abstract base class for quiz modes (Strategy pattern).

Defines the interface all quiz modes must implement.
"""

from abc import ABC, abstractmethod
from typing import TYPE_CHECKING, List, Optional

from models import Flashcard, QuizResult

if TYPE_CHECKING:
    from presentation import TerminalPresenter


class QuizMode(ABC):
    """Abstract base class for quiz modes.

    All quiz modes implement the same interface: accept a list of
    flashcards, run the quiz, return results. This satisfies the
    Strategy pattern for runtime mode selection.
    """

    def __init__(self, presenter: Optional["TerminalPresenter"] = None) -> None:
        """Initialize quiz mode with optional presenter.

        Args:
            presenter: TerminalPresenter for UI (optional for testing).
        """
        self.presenter = presenter

    @abstractmethod
    def run(self, cards: List[Flashcard]) -> QuizResult:
        """Run the quiz with given flashcards.

        Args:
            cards: Non-empty list of Flashcard objects.

        Returns:
            QuizResult with score, duration, and missed cards.

        Raises:
            ValueError: If cards list is empty.
        """
        pass
