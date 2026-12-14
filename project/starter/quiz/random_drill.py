"""Random drill quiz mode: mix of acronym and definition modes.

Randomly alternates between asking for acronym and definition.
"""

import random
import time
from typing import List, Optional

from models import Flashcard, QuizResult
from presentation import TerminalPresenter
from quiz.base import QuizMode


class RandomDrill(QuizMode):
    """Quiz mode: randomly mix acronym and definition questions.

    For each flashcard, randomly chooses whether to ask for
    acronym or definition, providing mixed challenge.
    """

    def __init__(self, presenter: Optional[TerminalPresenter] = None) -> None:
        """Initialize RandomDrill with optional presenter.

        Args:
            presenter: TerminalPresenter for UI (optional for testing).
        """
        self.presenter = presenter

    def run(self, cards: List[Flashcard]) -> QuizResult:
        """Run random drill quiz.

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
            # Randomly choose question type
            ask_for_acronym = random.choice([True, False])

            # Display question
            if ask_for_acronym:
                self._display_definition_question(card, index, len(cards))
                correct_answer = card.term
            else:
                self._display_acronym_question(card, index, len(cards))
                correct_answer = card.definition

            # Get answer and check
            user_answer = self._get_user_response()

            if self._check_answer(correct_answer, user_answer):
                score += 1
                self._display_feedback(True)
            else:
                missed_cards.append(card)
                self._display_feedback(False, correct_answer)

        duration = time.time() - start_time

        return QuizResult(
            score=score,
            total=len(cards),
            duration_seconds=duration,
            missed_cards=missed_cards,
        )

    def _shuffle_cards(self, cards: List[Flashcard]) -> List[Flashcard]:
        """Shuffle flashcard order for random drill.

        Args:
            cards: Original card list.

        Returns:
            Shuffled copy of card list.
        """
        shuffled = cards.copy()
        random.shuffle(shuffled)
        return shuffled

    def _display_definition_question(
        self, card: Flashcard, card_num: int, total: int
    ) -> None:
        """Display definition and ask for acronym.

        Args:
            card: The flashcard.
            card_num: Current position.
            total: Total cards.
        """
        if self.presenter:
            self.presenter.display_card(card, card_num, total)

    def _display_acronym_question(
        self, card: Flashcard, card_num: int, total: int
    ) -> None:
        """Display acronym and ask for definition.

        Args:
            card: The flashcard.
            card_num: Current position.
            total: Total cards.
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
            correct_answer: The correct answer.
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
