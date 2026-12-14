"""Tests for AcronymMode quiz implementation.

Tests quiz logic, scoring, answer checking, and feedback.
"""

from unittest.mock import MagicMock

import pytest

from config import AppConfig
from models import Flashcard, QuizResult
from presentation import TerminalPresenter
from quiz.acronym_mode import AcronymMode


class TestAcronymModeInitialization:
    """Test AcronymMode initialization."""

    def test_init_without_presenter(self):
        """Test initialization without presenter."""
        mode = AcronymMode()
        assert mode.presenter is None

    def test_init_with_presenter(self):
        """Test initialization with presenter."""
        config = AppConfig()
        presenter = TerminalPresenter(config)
        mode = AcronymMode(presenter)
        assert mode.presenter is presenter


class TestAcronymModeAnswerChecking:
    """Test answer validation logic."""

    def test_check_answer_exact_match(self):
        """Test exact match returns True."""
        mode = AcronymMode()
        assert mode._check_answer("API", "API") is True

    def test_check_answer_case_insensitive(self):
        """Test answer checking is case-insensitive."""
        mode = AcronymMode()
        assert mode._check_answer("API", "api") is True
        assert mode._check_answer("API", "Api") is True
        assert mode._check_answer("api", "API") is True

    def test_check_answer_whitespace_stripped(self):
        """Test leading/trailing whitespace is stripped."""
        mode = AcronymMode()
        assert mode._check_answer("API", "  API  ") is True
        assert mode._check_answer("DNS", "\tDNS\n") is True

    def test_check_answer_mismatch(self):
        """Test mismatched answer returns False."""
        mode = AcronymMode()
        assert mode._check_answer("API", "HTTP") is False
        assert mode._check_answer("DNS", "TCP") is False

    def test_check_answer_partial_match(self):
        """Test partial match returns False."""
        mode = AcronymMode()
        assert mode._check_answer("API", "AP") is False
        assert mode._check_answer("DNS", "DN") is False

    def test_check_answer_empty_strings(self):
        """Test empty string comparisons."""
        mode = AcronymMode()
        assert mode._check_answer("", "") is True
        assert mode._check_answer("API", "") is False
        assert mode._check_answer("", "API") is False


class TestAcronymModeUserResponse:
    """Test user response handling."""

    def test_get_user_response_no_presenter(self):
        """Test getting response without presenter returns empty string."""
        mode = AcronymMode()
        response = mode._get_user_response()
        assert response == ""

    def test_get_user_response_with_presenter(self):
        """Test getting response with presenter calls presenter."""
        config = AppConfig()
        presenter = TerminalPresenter(config)
        presenter.get_user_input = MagicMock(return_value="API")

        mode = AcronymMode(presenter)
        response = mode._get_user_response()

        assert response == "API"
        presenter.get_user_input.assert_called_once_with("Your answer: ")


class TestAcronymModeFeedback:
    """Test feedback display."""

    def test_display_feedback_no_presenter(self):
        """Test displaying feedback without presenter does nothing."""
        mode = AcronymMode()
        # Should not raise
        mode._display_feedback(True)
        mode._display_feedback(False, "API")

    def test_display_feedback_correct_with_presenter(self):
        """Test displaying correct answer feedback."""
        config = AppConfig()
        presenter = TerminalPresenter(config)
        presenter.display_message = MagicMock()

        mode = AcronymMode(presenter)
        mode._display_feedback(True)

        presenter.display_message.assert_called_once()
        call_args = presenter.display_message.call_args
        assert "Correct" in call_args[0][0]

    def test_display_feedback_incorrect_with_presenter(self):
        """Test displaying incorrect answer feedback."""
        config = AppConfig()
        presenter = TerminalPresenter(config)
        presenter.display_message = MagicMock()

        mode = AcronymMode(presenter)
        mode._display_feedback(False, "API")

        presenter.display_message.assert_called_once()
        call_args = presenter.display_message.call_args
        assert "Incorrect" in call_args[0][0]
        assert "API" in call_args[0][0]


class TestAcronymModeQuestionDisplay:
    """Test question display."""

    def test_display_question_no_presenter(self):
        """Test displaying question without presenter does nothing."""
        card = Flashcard("API", "Application Programming Interface")
        mode = AcronymMode()
        # Should not raise
        mode._display_question(card, 1, 10)

    def test_display_question_with_presenter(self):
        """Test displaying question calls presenter."""
        config = AppConfig()
        presenter = TerminalPresenter(config)
        presenter.display_card = MagicMock()

        card = Flashcard("API", "Application Programming Interface")
        mode = AcronymMode(presenter)
        mode._display_question(card, 1, 10)

        presenter.display_card.assert_called_once_with(card, 1, 10)


class TestAcronymModeQuizExecution:
    """Test quiz run method."""

    def test_run_with_no_cards_raises_error(self):
        """Test running with empty card list raises ValueError."""
        mode = AcronymMode()
        with pytest.raises(ValueError, match="empty flashcard list"):
            mode.run([])

    def test_run_single_correct_answer(self):
        """Test quiz with one card answered correctly."""
        cards = [Flashcard("API", "Application Programming Interface")]

        config = AppConfig()
        presenter = TerminalPresenter(config)
        presenter.get_user_input = MagicMock(return_value="API")
        presenter.display_message = MagicMock()
        presenter.display_card = MagicMock()

        mode = AcronymMode(presenter)
        result = mode.run(cards)

        assert result.score == 1
        assert result.total == 1
        assert len(result.missed_cards) == 0
        assert result.duration_seconds >= 0

    def test_run_single_incorrect_answer(self):
        """Test quiz with one card answered incorrectly (mocked)."""
        cards = [Flashcard("API", "Application Programming Interface")]

        config = AppConfig()
        presenter = TerminalPresenter(config)
        presenter.get_user_input = MagicMock(return_value="WRONG")
        presenter.display_message = MagicMock()
        presenter.display_card = MagicMock()

        mode = AcronymMode(presenter)
        result = mode.run(cards)

        assert result.score == 0
        assert result.total == 1
        assert len(result.missed_cards) == 1
        assert result.missed_cards[0] == cards[0]

    def test_run_multiple_cards_mixed_answers(self):
        """Test quiz with multiple cards and mixed results."""
        cards = [
            Flashcard("API", "Application Programming Interface"),
            Flashcard("DNS", "Domain Name System"),
            Flashcard("TCP", "Transmission Control Protocol"),
        ]

        config = AppConfig()
        presenter = TerminalPresenter(config)
        # Correct, Incorrect, Correct
        presenter.get_user_input = MagicMock(side_effect=["API", "WRONG", "TCP"])
        presenter.display_message = MagicMock()
        presenter.display_card = MagicMock()

        mode = AcronymMode(presenter)
        result = mode.run(cards)

        assert result.score == 2
        assert result.total == 3
        assert len(result.missed_cards) == 1
        assert result.missed_cards[0].term == "DNS"

    def test_run_all_correct(self):
        """Test quiz with all answers correct."""
        cards = [
            Flashcard("API", "Application Programming Interface"),
            Flashcard("DNS", "Domain Name System"),
        ]

        config = AppConfig()
        presenter = TerminalPresenter(config)
        presenter.get_user_input = MagicMock(side_effect=["API", "DNS"])
        presenter.display_message = MagicMock()
        presenter.display_card = MagicMock()

        mode = AcronymMode(presenter)
        result = mode.run(cards)

        assert result.score == 2
        assert result.total == 2
        assert len(result.missed_cards) == 0
        assert result.duration_seconds >= 0

    def test_run_all_incorrect(self):
        """Test quiz with all answers incorrect."""
        cards = [
            Flashcard("API", "Application Programming Interface"),
            Flashcard("DNS", "Domain Name System"),
        ]

        config = AppConfig()
        presenter = TerminalPresenter(config)
        presenter.get_user_input = MagicMock(side_effect=["WRONG1", "WRONG2"])
        presenter.display_message = MagicMock()
        presenter.display_card = MagicMock()

        mode = AcronymMode(presenter)
        result = mode.run(cards)

        assert result.score == 0
        assert result.total == 2
        assert len(result.missed_cards) == 2

    def test_run_result_type(self):
        """Test run returns proper QuizResult type."""
        cards = [Flashcard("API", "Application Programming Interface")]
        mode = AcronymMode()
        result = mode.run(cards)

        assert isinstance(result, QuizResult)
        assert isinstance(result.score, int)
        assert isinstance(result.total, int)
        assert isinstance(result.duration_seconds, float)
        assert isinstance(result.missed_cards, list)

    def test_run_duration_recorded(self):
        """Test that quiz duration is recorded as non-negative."""
        cards = [
            Flashcard("API", "Application Programming Interface"),
            Flashcard("DNS", "Domain Name System"),
        ]

        config = AppConfig()
        presenter = TerminalPresenter(config)
        presenter.get_user_input = MagicMock(side_effect=["API", "DNS"])
        presenter.display_message = MagicMock()
        presenter.display_card = MagicMock()

        mode = AcronymMode(presenter)
        result = mode.run(cards)

        # Duration should be recorded and non-negative
        assert result.duration_seconds >= 0
        assert isinstance(result.duration_seconds, float)

    def test_run_case_insensitive_scoring(self):
        """Test that scoring is case-insensitive."""
        cards = [Flashcard("API", "Application Programming Interface")]

        config = AppConfig()
        presenter = TerminalPresenter(config)
        presenter.get_user_input = MagicMock(return_value="api")
        presenter.display_message = MagicMock()
        presenter.display_card = MagicMock()

        mode = AcronymMode(presenter)
        result = mode.run(cards)

        assert result.score == 1
        assert len(result.missed_cards) == 0
