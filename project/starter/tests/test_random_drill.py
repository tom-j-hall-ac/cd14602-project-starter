"""Tests for RandomDrill quiz mode."""

import unittest
from unittest.mock import MagicMock, patch

from models import Flashcard, QuizResult
from presentation import TerminalPresenter
from quiz.random_drill import RandomDrill


class TestRandomDrillInitialization(unittest.TestCase):
    """Test RandomDrill initialization."""

    def test_init_without_presenter(self) -> None:
        """Test initialization without presenter."""
        mode = RandomDrill()
        self.assertIsNone(mode.presenter)

    def test_init_with_presenter(self) -> None:
        """Test initialization with presenter."""
        presenter = MagicMock(spec=TerminalPresenter)
        mode = RandomDrill(presenter)
        self.assertIs(mode.presenter, presenter)


class TestRandomDrillShuffling(unittest.TestCase):
    """Test card shuffling."""

    def test_shuffle_cards_returns_list(self) -> None:
        """Test shuffle returns a list."""
        cards = [
            Flashcard("A", "a"),
            Flashcard("B", "b"),
            Flashcard("C", "c"),
        ]
        mode = RandomDrill()
        shuffled = mode._shuffle_cards(cards)
        self.assertIsInstance(shuffled, list)
        self.assertEqual(len(shuffled), 3)

    def test_shuffle_preserves_all_cards(self) -> None:
        """Test shuffle preserves all cards."""
        cards = [
            Flashcard("A", "a"),
            Flashcard("B", "b"),
            Flashcard("C", "c"),
        ]
        mode = RandomDrill()
        shuffled = mode._shuffle_cards(cards)
        self.assertEqual(set(c.term for c in shuffled), set(c.term for c in cards))

    def test_shuffle_does_not_modify_original(self) -> None:
        """Test shuffle doesn't modify original list."""
        cards = [
            Flashcard("A", "a"),
            Flashcard("B", "b"),
            Flashcard("C", "c"),
        ]
        original_order = [c.term for c in cards]
        mode = RandomDrill()
        mode._shuffle_cards(cards)
        self.assertEqual([c.term for c in cards], original_order)


class TestRandomDrillAnswerChecking(unittest.TestCase):
    """Test answer checking logic."""

    def setUp(self) -> None:
        """Set up test mode."""
        self.mode = RandomDrill()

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


class TestRandomDrillUserResponse(unittest.TestCase):
    """Test user response handling."""

    def test_get_user_response_no_presenter(self) -> None:
        """Test response without presenter returns empty string."""
        mode = RandomDrill()
        response = mode._get_user_response()
        self.assertEqual(response, "")

    def test_get_user_response_with_presenter(self) -> None:
        """Test response with presenter calls get_user_input."""
        presenter = MagicMock(spec=TerminalPresenter)
        presenter.get_user_input.return_value = "HTTP"
        mode = RandomDrill(presenter)
        response = mode._get_user_response()
        self.assertEqual(response, "HTTP")
        presenter.get_user_input.assert_called_once_with("Your answer: ")


class TestRandomDrillFeedback(unittest.TestCase):
    """Test feedback display."""

    def test_display_feedback_no_presenter(self) -> None:
        """Test feedback without presenter does nothing."""
        mode = RandomDrill()
        mode._display_feedback(True)  # Should not raise
        mode._display_feedback(False, "correct")  # Should not raise

    def test_display_feedback_correct_with_presenter(self) -> None:
        """Test correct answer feedback."""
        presenter = MagicMock(spec=TerminalPresenter)
        mode = RandomDrill(presenter)
        mode._display_feedback(True)
        presenter.display_message.assert_called_once_with("✓ Correct!", "correct")

    def test_display_feedback_incorrect_with_presenter(self) -> None:
        """Test incorrect answer feedback."""
        presenter = MagicMock(spec=TerminalPresenter)
        mode = RandomDrill(presenter)
        mode._display_feedback(False, "HTTP")
        presenter.display_message.assert_called_once_with(
            "✗ Incorrect. The answer is: HTTP", "incorrect"
        )


class TestRandomDrillQuestionDisplay(unittest.TestCase):
    """Test question display."""

    def test_display_definition_question_no_presenter(self) -> None:
        """Test display without presenter."""
        card = Flashcard("API", "Application Programming Interface")
        mode = RandomDrill()
        mode._display_definition_question(card, 1, 5)  # Should not raise

    def test_display_definition_question_with_presenter(self) -> None:
        """Test display definition question with presenter."""
        card = Flashcard("API", "Application Programming Interface")
        presenter = MagicMock(spec=TerminalPresenter)
        mode = RandomDrill(presenter)
        mode._display_definition_question(card, 2, 5)
        presenter.display_card.assert_called_once_with(card, 2, 5)

    def test_display_acronym_question_with_presenter(self) -> None:
        """Test display acronym question with presenter."""
        card = Flashcard("API", "Application Programming Interface")
        presenter = MagicMock(spec=TerminalPresenter)
        mode = RandomDrill(presenter)
        mode._display_acronym_question(card, 2, 5)
        presenter.display_term.assert_called_once_with(card, 2, 5)


class TestRandomDrillQuizExecution(unittest.TestCase):
    """Test quiz execution."""

    def test_run_with_no_cards_raises_error(self) -> None:
        """Test that empty card list raises ValueError."""
        mode = RandomDrill()
        with self.assertRaises(ValueError):
            mode.run([])

    @patch("quiz.random_drill.random.shuffle")
    @patch("quiz.random_drill.random.choice")
    def test_run_single_card_acronym_question(self, mock_choice, mock_shuffle) -> None:
        """Test single card quiz with acronym question."""
        mock_shuffle.side_effect = lambda x: None
        mock_choice.return_value = True  # Ask for acronym
        card = Flashcard("API", "Application Programming Interface")
        presenter = MagicMock(spec=TerminalPresenter)
        presenter.get_user_input.return_value = "API"
        mode = RandomDrill(presenter)
        result = mode.run([card])
        self.assertEqual(result.score, 1)
        self.assertEqual(result.total, 1)
        self.assertEqual(len(result.missed_cards), 0)

    @patch("quiz.random_drill.random.shuffle")
    @patch("quiz.random_drill.random.choice")
    def test_run_single_card_definition_question(
        self, mock_choice, mock_shuffle
    ) -> None:
        """Test single card quiz with definition question."""
        mock_shuffle.side_effect = lambda x: None
        mock_choice.return_value = False  # Ask for definition
        card = Flashcard("API", "Application Programming Interface")
        presenter = MagicMock(spec=TerminalPresenter)
        presenter.get_user_input.return_value = "Application Programming Interface"
        mode = RandomDrill(presenter)
        result = mode.run([card])
        self.assertEqual(result.score, 1)
        self.assertEqual(result.total, 1)
        self.assertEqual(len(result.missed_cards), 0)

    @patch("quiz.random_drill.random.shuffle")
    @patch("quiz.random_drill.random.choice")
    def test_run_multiple_cards_mixed_questions(
        self, mock_choice, mock_shuffle
    ) -> None:
        """Test multiple cards with mixed question types."""
        # Don't actually shuffle for predictable test
        mock_shuffle.side_effect = lambda x: None
        mock_choice.side_effect = [
            True,
            False,
            True,
        ]  # Alternate question types
        cards = [
            Flashcard("API", "Application Programming Interface"),
            Flashcard("DNS", "Domain Name System"),
            Flashcard("HTTP", "HyperText Transfer Protocol"),
        ]
        presenter = MagicMock(spec=TerminalPresenter)
        presenter.get_user_input.side_effect = [
            "API",  # Correct acronym for card 1
            "wrong",  # Incorrect definition for card 2
            "HTTP",  # Correct acronym for card 3
        ]
        mode = RandomDrill(presenter)
        result = mode.run(cards)
        self.assertEqual(result.score, 2)
        self.assertEqual(result.total, 3)
        self.assertEqual(len(result.missed_cards), 1)
        self.assertIn(cards[1], result.missed_cards)

    @patch("quiz.random_drill.random.shuffle")
    @patch("quiz.random_drill.random.choice")
    def test_run_all_correct(self, mock_choice, mock_shuffle) -> None:
        """Test all cards answered correctly."""
        mock_shuffle.side_effect = lambda x: None
        mock_choice.side_effect = [True, False]
        cards = [
            Flashcard("API", "Application Programming Interface"),
            Flashcard("DNS", "Domain Name System"),
        ]
        presenter = MagicMock(spec=TerminalPresenter)
        presenter.get_user_input.side_effect = [
            "API",
            "Domain Name System",
        ]
        mode = RandomDrill(presenter)
        result = mode.run(cards)
        self.assertEqual(result.score, 2)
        self.assertEqual(result.total, 2)
        self.assertEqual(len(result.missed_cards), 0)

    @patch("quiz.random_drill.random.shuffle")
    @patch("quiz.random_drill.random.choice")
    def test_run_all_incorrect(self, mock_choice, mock_shuffle) -> None:
        """Test all cards answered incorrectly."""
        mock_shuffle.side_effect = lambda x: None
        mock_choice.side_effect = [True, False]
        cards = [
            Flashcard("API", "Application Programming Interface"),
            Flashcard("DNS", "Domain Name System"),
        ]
        presenter = MagicMock(spec=TerminalPresenter)
        presenter.get_user_input.side_effect = ["wrong1", "wrong2"]
        mode = RandomDrill(presenter)
        result = mode.run(cards)
        self.assertEqual(result.score, 0)
        self.assertEqual(result.total, 2)
        self.assertEqual(len(result.missed_cards), 2)

    def test_run_result_type(self) -> None:
        """Test that run returns QuizResult."""
        cards = [Flashcard("API", "Application Programming Interface")]
        presenter = MagicMock(spec=TerminalPresenter)
        presenter.get_user_input.return_value = "correct"
        mode = RandomDrill(presenter)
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
        mode = RandomDrill(presenter)
        result = mode.run(cards)
        self.assertGreater(result.duration_seconds, 0)


if __name__ == "__main__":
    unittest.main()
