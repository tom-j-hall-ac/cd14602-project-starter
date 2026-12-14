"""Entry point for Flashcard Quizzer CLI application.

Orchestrates loading configuration, flashcards, instantiating quiz
modes, and displaying results.
"""

import argparse
import sys
from typing import List, Optional

from config import AppConfig
from utils.file_handler import load_flashcards
from models import Flashcard, QuizResult
from presentation import TerminalPresenter
from quiz.adaptive_mode import AdaptiveMode
from quiz.base import QuizMode
from quiz.factory import QuizModeFactory
from quiz.random_mode import RandomMode
from quiz.sequential_mode import SequentialMode


def _register_modes() -> None:
    """Register all available quiz modes with the factory."""
    QuizModeFactory.register("sequential", SequentialMode)
    QuizModeFactory.register("random", RandomMode)
    QuizModeFactory.register("adaptive", AdaptiveMode)


def main(args: Optional[List[str]] = None) -> int:
    """Main entry point for Flashcard Quizzer CLI.

    Parses command-line arguments, loads configuration, flashcards,
    runs quiz, and displays results.

    Args:
        args: Command-line arguments (defaults to sys.argv[1:]).

    Returns:
        Exit code (0 for success, non-zero for errors).
    """
    if args is None:
        args = sys.argv[1:]

    try:
        _register_modes()
        config = _parse_arguments(args)
        flashcards = _get_flashcards(config)
        presenter = TerminalPresenter(config)
        quiz_mode = _create_quiz_mode(config, presenter)
        result = _run_quiz(quiz_mode, flashcards)
        presenter.display_result(result)
        return 0
    except FileNotFoundError as e:
        print(f"Error: {e}", file=sys.stderr)
        return 2
    except ValueError as e:
        print(f"Error: {e}", file=sys.stderr)
        return 1
    except KeyboardInterrupt:
        print("\nQuiz cancelled by user", file=sys.stderr)
        return 130
    except Exception as e:
        print(f"Unexpected error: {e}", file=sys.stderr)
        return 1


def _parse_arguments(args: List[str]) -> AppConfig:
    """Parse command-line arguments and merge with config file.

    Args:
        args: Command-line arguments.

    Returns:
        Merged AppConfig with CLI overrides.

    Raises:
        SystemExit: If arguments invalid or help requested.
    """
    parser = argparse.ArgumentParser(
        description="Flashcard Quizzer - Learn with spaced repetition",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="Examples:\n"
        "  python main.py --mode sequential --file data/glossary.json\n"
        "  python main.py -m adaptive -f data/python_basics.json",
    )

    parser.add_argument(
        "-f", "--file", type=str, help="Path to specific flashcard JSON file"
    )
    parser.add_argument(
        "-d",
        "--data-dir",
        type=str,
        help="Directory containing flashcard JSON files (default: ./data)",
    )
    parser.add_argument(
        "--mask",
        type=str,
        help="Glob pattern for flashcard files (default: *.json)",
    )
    parser.add_argument(
        "-m",
        "--mode",
        type=str,
        help="Quiz mode: sequential, random, adaptive (default: sequential)",
    )

    parsed = parser.parse_args(args)

    # Start with default config
    config = AppConfig()

    # If a specific file is provided, store it for load_flashcards to handle
    if parsed.file:
        config._file_path = parsed.file
    elif parsed.data_dir:
        config.data_dir = parsed.data_dir

    if parsed.mask:
        config.file_mask = parsed.mask
    if parsed.mode:
        config.mode = parsed.mode

    return config


def _get_flashcards(config: AppConfig) -> List[Flashcard]:
    """Load flashcards from configured data directory.

    Args:
        config: Application configuration.

    Returns:
        List of loaded Flashcard objects.

    Raises:
        FileNotFoundError: If data directory not found.
        ValueError: If no flashcards loaded.
    """
    return load_flashcards(config)


def _create_quiz_mode(config: AppConfig, presenter: TerminalPresenter) -> QuizMode:
    """Create quiz mode instance using factory.

    Args:
        config: Application configuration.
        presenter: Terminal presenter for UI.

    Returns:
        QuizMode instance for the configured mode.

    Raises:
        ValueError: If mode name invalid.
    """
    mode_class = QuizModeFactory.MODES[config.mode]
    return mode_class(presenter)


def _run_quiz(quiz_mode: QuizMode, cards: List[Flashcard]) -> QuizResult:
    """Execute quiz with given mode and flashcards.

    Args:
        quiz_mode: Quiz strategy implementation.
        cards: List of flashcards to quiz on.

    Returns:
        QuizResult with score and stats.

    Raises:
        Exception: Propagated from quiz mode.
    """
    return quiz_mode.run(cards)


if __name__ == "__main__":
    sys.exit(main())
