"""Tests for DefinitionMode quiz mode."""

import unittest
from unittest.mock import MagicMock

from models import Flashcard, QuizResult
from presentation import TerminalPresenter
from quiz.definition_mode import DefinitionMode


class TestDefinitionModeInitialization(unittest.TestCase):
    """Test DefinitionMode initialization."""

    def test_init_without_presenter(self) -> None:
        """Test initialization without presenter."""
        mode = DefinitionMode()
        self.assertIsNone(mode.presenter)

    def test_init_with_presenter(self) -> None:
        """Test initialization with presenter."""
        presenter = MagicMock(spec=TerminalPresenter)
        mode = DefinitionMode(presenter)
        self.assertIs(mode.presenter, presenter)


class TestDefinitionModeAnswerChecking(unittest.TestCase):
    """Test answer checking logic."""

    def setUp(self) -> None:
        """Set up test mode."""
        self.mode = DefinitionMode()

    def test_check_answer_exact_match(self) -> None:
        """Test exact answer match."""
        self.assertTrue(self.mode._check_answer("API", "API"))

    def test_check_answer_case_insensitive(self) -> None:
        """Test case-insensitive matching."""
        self.assertTrue(self.mode._check_answer("API", "api"))
        self.assertTrue(self.mode._check_answer("api", "API"))

    def test_check_answer_whitespace_stripped(self) -> None:
        """Test whitespace handling."""
        self.assertTrue(self.mode._check_answer("API", "  API  "))
        self.assertTrue(self.mode._check_answer("API", "\tAPI\n"))

    def test_check_answer_mismatch(self) -> None:
        """Test mismatched answers."""
        self.assertFalse(self.mode._check_answer("API", "HTTP"))

    def test_check_answer_partial_match(self) -> None:
        """Test partial matches are not accepted."""
        self.assertFalse(self.mode._check_answer("API", "AP"))

    def test_check_answer_empty_strings(self) -> None:
        """Test empty string handling."""
        self.assertTrue(self.mode._check_answer("", ""))
        self.assertFalse(self.mode._check_answer("API", ""))


class TestDefinitionModeUserResponse(unittest.TestCase):
    """Test user response handling."""

    def test_get_user_response_no_presenter(self) -> None:
        """Test response without presenter returns empty string."""
        mode = DefinitionMode()
        response = mode._get_user_response()
        self.assertEqual(response, "")

    def test_get_user_response_with_presenter(self) -> None:
        """Test response with presenter calls get_user_input."""
        presenter = MagicMock(spec=TerminalPresenter)
        presenter.get_user_input.return_value = "HTTP"
        mode = DefinitionMode(presenter)
        response = mode._get_user_response()
        self.assertEqual(response, "HTTP")
        presenter.get_user_input.assert_called_once_with("Your answer: ")


class TestDefinitionModeFeedback(unittest.TestCase):
    """Test feedback display."""

    def test_display_feedback_no_presenter(self) -> None:
        """Test feedback without presenter does nothing."""
        mode = DefinitionMode()
        mode._display_feedback(True)  # Should not raise
        mode._display_feedback(False, "correct")  # Should not raise

    def test_display_feedback_correct_with_presenter(self) -> None:
        """Test correct answer feedback."""
        presenter = MagicMock(spec=TerminalPresenter)
        mode = DefinitionMode(presenter)
        mode._display_feedback(True)
        presenter.display_message.assert_called_once_with("✓ Correct!", "correct")

    def test_display_feedback_incorrect_with_presenter(self) -> None:
        """Test incorrect answer feedback."""
        presenter = MagicMock(spec=TerminalPresenter)
        mode = DefinitionMode(presenter)
        mode._display_feedback(False, "HTTP")
        presenter.display_message.assert_called_once_with(
            "✗ Incorrect. The answer is: HTTP", "incorrect"
        )


class TestDefinitionModeQuestionDisplay(unittest.TestCase):
    """Test question display."""

    def test_display_question_no_presenter(self) -> None:
        """Test display without presenter."""
        card = Flashcard("API", "Application Programming Interface")
        mode = DefinitionMode()
        mode._display_question(card, 1, 5)  # Should not raise

    def test_display_question_with_presenter(self) -> None:
        """Test display with presenter."""
        card = Flashcard("API", "Application Programming Interface")
        presenter = MagicMock(spec=TerminalPresenter)
        mode = DefinitionMode(presenter)
        mode._display_question(card, 2, 5)
        presenter.display_term.assert_called_once_with(card, 2, 5)


class TestDefinitionModeQuizExecution(unittest.TestCase):
    """Test quiz execution."""

    def test_run_with_no_cards_raises_error(self) -> None:
        """Test that empty card list raises ValueError."""
        mode = DefinitionMode()
        with self.assertRaises(ValueError):
            mode.run([])

    def test_run_single_correct_answer(self) -> None:
        """Test single card quiz with correct answer."""
        card = Flashcard("API", "Application Programming Interface")
        presenter = MagicMock(spec=TerminalPresenter)
        presenter.get_user_input.return_value = "Application Programming Interface"
        mode = DefinitionMode(presenter)
        result = mode.run([card])
        self.assertEqual(result.score, 1)
        self.assertEqual(result.total, 1)
        self.assertEqual(len(result.missed_cards), 0)

    def test_run_single_incorrect_answer(self) -> None:
        """Test single card quiz with incorrect answer."""
        card = Flashcard("API", "Application Programming Interface")
        presenter = MagicMock(spec=TerminalPresenter)
        presenter.get_user_input.return_value = "wrong"
        mode = DefinitionMode(presenter)
        result = mode.run([card])
        self.assertEqual(result.score, 0)
        self.assertEqual(result.total, 1)
        self.assertIn(card, result.missed_cards)

    def test_run_multiple_cards_mixed_answers(self) -> None:
        """Test multiple cards with mixed correct/incorrect."""
        cards = [
            Flashcard("API", "Application Programming Interface"),
            Flashcard("DNS", "Domain Name System"),
            Flashcard("HTTP", "HyperText Transfer Protocol"),
        ]
        presenter = MagicMock(spec=TerminalPresenter)
        presenter.get_user_input.side_effect = [
            "Application Programming Interface",
            "wrong",
            "HyperText Transfer Protocol",
        ]
        mode = DefinitionMode(presenter)
        result = mode.run(cards)
        self.assertEqual(result.score, 2)
        self.assertEqual(result.total, 3)
        self.assertEqual(len(result.missed_cards), 1)
        self.assertIn(cards[1], result.missed_cards)

    def test_run_all_correct(self) -> None:
        """Test all cards answered correctly."""
        cards = [
            Flashcard("API", "Application Programming Interface"),
            Flashcard("DNS", "Domain Name System"),
        ]
        presenter = MagicMock(spec=TerminalPresenter)
        presenter.get_user_input.side_effect = [
            "Application Programming Interface",
            "Domain Name System",
        ]
        mode = DefinitionMode(presenter)
        result = mode.run(cards)
        self.assertEqual(result.score, 2)
        self.assertEqual(result.total, 2)
        self.assertEqual(len(result.missed_cards), 0)

    def test_run_all_incorrect(self) -> None:
        """Test all cards answered incorrectly."""
        cards = [
            Flashcard("API", "Application Programming Interface"),
            Flashcard("DNS", "Domain Name System"),
        ]
        presenter = MagicMock(spec=TerminalPresenter)
        presenter.get_user_input.side_effect = ["wrong1", "wrong2"]
        mode = DefinitionMode(presenter)
        result = mode.run(cards)
        self.assertEqual(result.score, 0)
        self.assertEqual(result.total, 2)
        self.assertEqual(len(result.missed_cards), 2)

    def test_run_result_type(self) -> None:
        """Test that run returns QuizResult."""
        cards = [Flashcard("API", "Application Programming Interface")]
        presenter = MagicMock(spec=TerminalPresenter)
        presenter.get_user_input.return_value = "correct"
        mode = DefinitionMode(presenter)
        result = mode.run(cards)
        self.assertIsInstance(result, QuizResult)
        self.assertTrue(hasattr(result, "score"))
        self.assertTrue(hasattr(result, "total"))
        self.assertTrue(hasattr(result, "duration_seconds"))
        self.assertTrue(hasattr(result, "missed_cards"))

    def test_run_duration_recorded(self) -> None:
        """Test that quiz duration is recorded."""
        cards = [Flashcard("API", "Application Programming Interface")]
        presenter = MagicMock(spec=TerminalPresenter)
        presenter.get_user_input.return_value = "correct"
        mode = DefinitionMode(presenter)
        result = mode.run(cards)
        self.assertGreater(result.duration_seconds, 0)

    def test_run_case_insensitive_scoring(self) -> None:
        """Test case-insensitive answer scoring."""
        cards = [Flashcard("API", "Application Programming Interface")]
        presenter = MagicMock(spec=TerminalPresenter)
        presenter.get_user_input.return_value = "application programming interface"
        mode = DefinitionMode(presenter)
        result = mode.run(cards)
        self.assertEqual(result.score, 1)


if __name__ == "__main__":
    unittest.main()
