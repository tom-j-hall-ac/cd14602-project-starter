"""Integration tests for full quiz session.

Tests end-to-end quiz flow including loading, mode selection,
and results calculation.
"""

import json
import os
import tempfile
from unittest.mock import MagicMock

from config import AppConfig
from models import Flashcard, QuizResult
from presentation import TerminalPresenter
from quiz.adaptive_mode import AdaptiveMode
from quiz.factory import QuizModeFactory
from quiz.random_mode import RandomMode
from quiz.sequential_mode import SequentialMode
from utils.file_handler import load_flashcards


class TestFullQuizSession:
    """Test complete quiz session flow."""

    def test_full_session_loads_and_runs_quiz(self):
        """Test a complete quiz session end-to-end."""
        with tempfile.TemporaryDirectory() as tmpdir:
            test_file = os.path.join(tmpdir, "test.json")
            data = [
                {
                    "term": "API",
                    "definition": "Application Programming Interface",
                },
                {"term": "CLI", "definition": "Command Line Interface"},
                {"term": "CPU", "definition": "Central Processing Unit"},
            ]
            with open(test_file, "w") as f:
                json.dump(data, f)

            config = AppConfig(data_dir=tmpdir, mode="sequential")
            cards = load_flashcards(config)

            assert len(cards) == 3
            assert all(isinstance(card, Flashcard) for card in cards)

            presenter = MagicMock(spec=TerminalPresenter)
            presenter.get_user_input.side_effect = [
                "Application Programming Interface",
                "Command Line Interface",
                "Central Processing Unit",
            ]

            mode = SequentialMode(presenter)
            result = mode.run(cards)

            assert isinstance(result, QuizResult)
            assert result.score == 3
            assert result.total == 3
            assert result.duration_seconds >= 0

    def test_full_session_with_some_incorrect_answers(self):
        """Test quiz session with mixed correct and incorrect answers."""
        cards = [
            Flashcard("API", "Application Programming Interface"),
            Flashcard("CLI", "Command Line Interface"),
            Flashcard("CPU", "Central Processing Unit"),
        ]

        presenter = MagicMock(spec=TerminalPresenter)
        # First correct, second wrong, third correct
        presenter.get_user_input.side_effect = [
            "Application Programming Interface",
            "wrong answer",
            "Central Processing Unit",
        ]

        mode = SequentialMode(presenter)
        result = mode.run(cards)

        assert result.score == 2
        assert result.total == 3
        assert len(result.missed_cards) == 1
        assert result.missed_cards[0].term == "CLI"

    def test_adaptive_mode_full_session(self):
        """Test full session with adaptive mode."""
        cards = [
            Flashcard("API", "Application Programming Interface"),
            Flashcard("CLI", "Command Line Interface"),
        ]

        presenter = MagicMock(spec=TerminalPresenter)
        # First pass: answer first correctly, second wrong
        # Second pass: answer the missed card correctly
        presenter.get_user_input.side_effect = [
            "Application Programming Interface",
            "wrong",
            "Command Line Interface",
        ]

        mode = AdaptiveMode(presenter)
        result = mode.run(cards)

        # Total in results should be 2 (original count)
        assert result.total == 2
        # Score should be 2 (both correct on final pass)
        assert result.score == 2


class TestQuizResultsCalculation:
    """Test accuracy calculation in quiz results."""

    def test_quiz_result_accuracy_calculation(self):
        """Test that quiz results calculate accuracy correctly."""
        cards = [
            Flashcard("term1", "definition1"),
            Flashcard("term2", "definition2"),
            Flashcard("term3", "definition3"),
        ]

        presenter = MagicMock(spec=TerminalPresenter)
        presenter.get_user_input.side_effect = [
            "definition1",
            "wrong",
            "definition3",
        ]

        mode = SequentialMode(presenter)
        result = mode.run(cards)

        assert result.score == 2
        assert result.total == 3
        assert len(result.missed_cards) == 1

    def test_quiz_all_correct(self):
        """Test quiz results when all answers are correct."""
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

        assert result.score == result.total
        assert len(result.missed_cards) == 0

    def test_quiz_all_incorrect(self):
        """Test quiz results when all answers are incorrect."""
        cards = [
            Flashcard("API", "Application Programming Interface"),
            Flashcard("CLI", "Command Line Interface"),
        ]

        presenter = MagicMock(spec=TerminalPresenter)
        presenter.get_user_input.side_effect = [
            "wrong1",
            "wrong2",
        ]

        mode = SequentialMode(presenter)
        result = mode.run(cards)

        assert result.score == 0
        assert len(result.missed_cards) == 2


class TestMultipleModes:
    """Test that different modes produce valid results."""

    def setup_method(self):
        """Clear factory before each test."""
        QuizModeFactory.MODES.clear()

    def test_all_modes_produce_valid_results(self):
        """Test that sequential, random, and adaptive modes all work."""
        cards = [
            Flashcard("API", "Application Programming Interface"),
            Flashcard("CLI", "Command Line Interface"),
        ]

        presenter = MagicMock(spec=TerminalPresenter)
        presenter.get_user_input.side_effect = [
            "Application Programming Interface",
            "Command Line Interface",
        ] * 3

        modes = [
            SequentialMode(presenter),
            RandomMode(presenter),
            AdaptiveMode(presenter),
        ]

        for mode in modes:
            presenter.get_user_input.side_effect = [
                "Application Programming Interface",
                "Command Line Interface",
            ]
            result = mode.run(cards)
            assert isinstance(result, QuizResult)
            assert result.total == 2
