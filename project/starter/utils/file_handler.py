"""JSON validation and flashcard loading for Flashcard Quizzer.

Loads flashcards from JSON files in data directory with validation
and error handling.
"""

import glob
import json
import os
import re
from typing import List

from config import AppConfig
from models import Flashcard


def strip_ansi_codes(text: str) -> str:
    """Remove ANSI escape sequences from text for safe terminal output.

    Prevents terminal escape sequence injection attacks when displaying
    untrusted data (e.g., from JSON files that may have been modified).

    Args:
        text: Text potentially containing ANSI escape sequences.

    Returns:
        Text with all ANSI escape sequences removed.
    """
    ansi_escape = re.compile(r"\x1B(?:[@-Z\\-_]|\[[0-?]*[ -/]*[@-~])")
    return ansi_escape.sub("", text)


def load_flashcards(config: AppConfig) -> List[Flashcard]:
    """Load all flashcards matching file_mask from data_dir.

    Args:
        config: AppConfig with data_dir and file_mask.

    Returns:
        List of Flashcard objects.

    Raises:
        FileNotFoundError: If data_dir or file doesn't exist.
        ValueError: If no files found or JSON invalid.
    """
    # Check if loading a specific file (via --file argument)
    if hasattr(config, "_file_path") and config._file_path:
        return load_flashcards_from_file(config._file_path)

    if not os.path.exists(config.data_dir):
        raise FileNotFoundError(f"Data directory not found: {config.data_dir}")

    pattern = os.path.join(config.data_dir, config.file_mask)
    files = glob.glob(pattern)

    if not files:
        raise ValueError(
            f"No flashcard files found in {config.data_dir} "
            f"matching {config.file_mask}"
        )

    flashcards: List[Flashcard] = []
    for file_path in sorted(files):
        flashcards.extend(_load_json_file(file_path))

    if not flashcards:
        raise ValueError("No valid flashcards loaded from any file")

    return flashcards


def load_flashcards_from_file(file_path: str) -> List[Flashcard]:
    """Load flashcards from a specific file.

    Args:
        file_path: Path to flashcard JSON file.

    Returns:
        List of Flashcard objects.

    Raises:
        FileNotFoundError: If file doesn't exist.
        ValueError: If JSON invalid.
    """
    if not os.path.exists(file_path):
        raise FileNotFoundError(f"Flashcard file not found: {file_path}")

    flashcards = _load_json_file(file_path)

    if not flashcards:
        raise ValueError(f"No valid flashcards loaded from {file_path}")

    return flashcards


def _load_json_file(file_path: str) -> List[Flashcard]:
    """Load single JSON file and validate structure.

    Args:
        file_path: Path to JSON file.

    Returns:
        List of validated Flashcard objects.

    Raises:
        ValueError: If JSON invalid or missing required fields.
    """
    try:
        with open(file_path, "r") as f:
            data = json.load(f)
    except json.JSONDecodeError as e:
        raise ValueError(f"Malformed JSON in {file_path}: {e}")
    except IOError as e:
        raise ValueError(f"Cannot read file {file_path}: {e}")

    if not isinstance(data, list):
        raise ValueError(
            f"JSON in {file_path} must be an array, got {type(data).__name__}"
        )

    flashcards: List[Flashcard] = []
    for index, item in enumerate(data):
        try:
            flashcard = _validate_flashcard_dict(item, file_path, index)
            flashcards.append(flashcard)
        except ValueError as e:
            raise ValueError(f"{file_path}[{index}]: {e}")

    return flashcards


def _validate_flashcard_dict(data: dict, file_path: str, index: int) -> Flashcard:
    """Validate dict has required fields and return Flashcard.

    Args:
        data: Dictionary to validate.
        file_path: File path for error messages.
        index: Array index for error messages.

    Returns:
        Validated Flashcard object.

    Raises:
        ValueError: If missing required fields or invalid types.
    """
    if not isinstance(data, dict):
        raise ValueError(f"Expected dict, got {type(data).__name__}")

    missing = Flashcard.REQUIRED_COLUMNS - set(data.keys())
    if missing:
        raise ValueError(f"Missing required fields: {missing}")

    term = data.get("term", "")
    definition = data.get("definition", "")

    if not term:
        raise ValueError("'term' field cannot be empty")
    if not definition:
        raise ValueError("'definition' field cannot be empty")

    try:
        return Flashcard(term=term, definition=definition)
    except ValueError as e:
        raise ValueError(str(e))
