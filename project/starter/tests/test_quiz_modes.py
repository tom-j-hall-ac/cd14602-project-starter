"""Tests for quiz modes and factory.

Tests quiz mode factory, mode creation, and adaptive mode behavior.
"""

from unittest.mock import MagicMock

import pytest

from models import Flashcard, QuizResult
from presentation import TerminalPresenter
from quiz.adaptive_mode import AdaptiveMode
from quiz.base import QuizMode
from quiz.factory import QuizModeFactory
from quiz.random_mode import RandomMode
from quiz.sequential_mode import SequentialMode


class MockQuizMode(QuizMode):
    """Mock quiz mode for testing."""

    def run(self, cards):
        """Mock implementation."""
        pass


class AnotherMockMode(QuizMode):
    """Another mock quiz mode for testing."""

    def run(self, cards):
        """Mock implementation."""
        pass


class TestQuizModeFactory:
    """Test quiz mode factory."""

    def setup_method(self):
        """Clear factory before each test."""
        QuizModeFactory.MODES.clear()

    def test_quiz_mode_factory_registration(self):
        """Test registering modes with factory."""
        QuizModeFactory.register("test", MockQuizMode)
        assert QuizModeFactory.is_registered("test")

    def test_quiz_mode_factory_returns_correct_class(self):
        """Test factory returns correct mode class."""
        QuizModeFactory.register("sequential", SequentialMode)
        QuizModeFactory.register("random", RandomMode)
        QuizModeFactory.register("adaptive", AdaptiveMode)

        seq_mode = QuizModeFactory.create("sequential")
        rand_mode = QuizModeFactory.create("random")
        adapt_mode = QuizModeFactory.create("adaptive")

        assert isinstance(seq_mode, SequentialMode)
        assert isinstance(rand_mode, RandomMode)
        assert isinstance(adapt_mode, AdaptiveMode)

    def test_quiz_mode_factory_error_on_unknown_mode(self):
        """Test factory raises error for unknown mode."""
        QuizModeFactory.register("test", MockQuizMode)
        with pytest.raises(ValueError, match="Unknown quiz mode"):
            QuizModeFactory.create("unknown")

    def test_quiz_mode_factory_available_modes(self):
        """Test factory returns list of available modes."""
        QuizModeFactory.register("sequential", SequentialMode)
        QuizModeFactory.register("random", RandomMode)
        modes = QuizModeFactory.available_modes()
        assert "sequential" in modes
        assert "random" in modes


class TestSequentialMode:
    """Test SequentialMode quiz."""

    def test_sequential_mode_runs_quiz(self):
        """Test sequential mode can run a quiz."""
        cards = [
            Flashcard("API", "Application Programming Interface"),
            Flashcard("CLI", "Command Line Interface"),
        ]
        presenter = MagicMock(spec=TerminalPresenter)
        presenter.get_user_input.side_effect = [
            "Application Programming Interface",
            "Command Line Interface",
        ]

        mode = SequentialMode(presenter)
        result = mode.run(cards)

        assert isinstance(result, QuizResult)
        assert result.score == 2
        assert result.total == 2

    def test_sequential_mode_empty_cards_raises_error(self):
        """Test sequential mode raises error on empty cards."""
        mode = SequentialMode()
        with pytest.raises(ValueError, match="Cannot run quiz with empty"):
            mode.run([])


class TestRandomMode:
    """Test RandomMode quiz."""

    def test_random_mode_runs_quiz(self):
        """Test random mode can run a quiz."""
        cards = [
            Flashcard("API", "Application Programming Interface"),
            Flashcard("CLI", "Command Line Interface"),
        ]
        presenter = MagicMock(spec=TerminalPresenter)
        presenter.get_user_input.side_effect = [
            "Application Programming Interface",
            "Command Line Interface",
        ]

        mode = RandomMode(presenter)
        result = mode.run(cards)

        assert isinstance(result, QuizResult)
        assert result.total == 2

    def test_random_mode_empty_cards_raises_error(self):
        """Test random mode raises error on empty cards."""
        mode = RandomMode()
        with pytest.raises(ValueError, match="Cannot run quiz with empty"):
            mode.run([])


class TestAdaptiveMode:
    """Test AdaptiveMode quiz behavior."""

    def test_adaptive_mode_runs_quiz(self):
        """Test adaptive mode can run a quiz."""
        cards = [
            Flashcard("API", "Application Programming Interface"),
            Flashcard("CLI", "Command Line Interface"),
        ]
        presenter = MagicMock(spec=TerminalPresenter)
        presenter.get_user_input.side_effect = [
            "Application Programming Interface",
            "Command Line Interface",
        ]

        mode = AdaptiveMode(presenter)
        result = mode.run(cards)

        assert isinstance(result, QuizResult)
        assert result.total == 2

    def test_adaptive_mode_repeats_incorrect_questions(self):
        """Test that adaptive mode repeats incorrectly answered questions."""
        cards = [
            Flashcard("API", "Application Programming Interface"),
            Flashcard("CLI", "Command Line Interface"),
        ]
        presenter = MagicMock(spec=TerminalPresenter)
        # First answer both wrong, then correct on retry
        presenter.get_user_input.side_effect = [
            "wrong1",
            "wrong2",
            "Application Programming Interface",
            "Command Line Interface",
        ]

        mode = AdaptiveMode(presenter)
        result = mode.run(cards)

        # Total displayed should be 4 (initial 2 + repeat 2)
        assert presenter.get_user_input.call_count == 4
        # Score should be 2 (correct answers on retry)
        assert result.score == 2

    def test_adaptive_mode_empty_cards_raises_error(self):
        """Test adaptive mode raises error on empty cards."""
        mode = AdaptiveMode()
        with pytest.raises(ValueError, match="Cannot run quiz with empty"):
            mode.run([])
