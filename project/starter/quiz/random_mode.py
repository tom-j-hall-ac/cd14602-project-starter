"""Random quiz mode: shuffled card order.

Cards are presented in random order each quiz session.
"""

import random
import time
from typing import List, Optional

from models import Flashcard, QuizResult
from presentation import TerminalPresenter
from quiz.base import QuizMode


class RandomMode(QuizMode):
    """Quiz mode: present flashcards in shuffled order.

    Shuffles the deck before presenting each flashcard in random order,
    asking for the definition given the term.
    """

    def __init__(self, presenter: Optional[TerminalPresenter] = None) -> None:
        """Initialize RandomMode with optional presenter.

        Args:
            presenter: TerminalPresenter for UI (optional for testing).
        """
        self.presenter = presenter

    def run(self, cards: List[Flashcard]) -> QuizResult:
        """Run random quiz.

        Args:
            cards: List of flashcards to quiz on.

        Returns:
            QuizResult with score, duration, and missed cards.

        Raises:
            ValueError: If cards list is empty.
        """
        if not cards:
            raise ValueError("Cannot run quiz with empty flashcard list")

        start_time = time.time()
        score = 0
        missed_cards: List[Flashcard] = []
        shuffled_cards = self._shuffle_cards(cards)

        for index, card in enumerate(shuffled_cards, 1):
            self._display_question(card, index, len(cards))
            user_answer = self._get_user_response()

            if self._check_answer(card.definition, user_answer):
                score += 1
                self._display_feedback(True)
            else:
                missed_cards.append(card)
                self._display_feedback(False, card.definition)

        duration = time.time() - start_time

        return QuizResult(
            score=score,
            total=len(cards),
            duration_seconds=duration,
            missed_cards=missed_cards,
        )

    def _shuffle_cards(self, cards: List[Flashcard]) -> List[Flashcard]:
        """Shuffle flashcard order for random mode.

        Args:
            cards: Original card list.

        Returns:
            Shuffled copy of card list.
        """
        shuffled = cards.copy()
        random.shuffle(shuffled)
        return shuffled

    def _display_question(self, card: Flashcard, card_num: int, total: int) -> None:
        """Display the term, ask for definition.

        Args:
            card: The flashcard to display.
            card_num: Current card number.
            total: Total number of cards.
        """
        if self.presenter:
            self.presenter.display_term(card, card_num, total)

    def _get_user_response(self) -> str:
        """Get user input for their answer.

        Returns:
            User's response string.
        """
        if self.presenter:
            return self.presenter.get_user_input("Your answer: ")
        return ""

    def _check_answer(self, correct_answer: str, user_answer: str) -> bool:
        """Check if user answer matches correct answer.

        Args:
            correct_answer: The correct definition.
            user_answer: User's provided answer.

        Returns:
            True if answer is correct (case-insensitive).
        """
        return user_answer.strip().lower() == correct_answer.lower()

    def _display_feedback(self, correct: bool, correct_answer: str = "") -> None:
        """Display feedback on user's answer.

        Args:
            correct: Whether answer was correct.
            correct_answer: Correct answer to show if wrong.
        """
        if not self.presenter:
            return

        if correct:
            self.presenter.display_message("✓ Correct!", "correct")
        else:
            msg = f"✗ Incorrect. The answer is: {correct_answer}"
            self.presenter.display_message(msg, "incorrect")
