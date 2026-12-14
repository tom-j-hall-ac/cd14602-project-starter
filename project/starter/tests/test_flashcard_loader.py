"""Tests for flashcard loader and JSON validation.

Tests loading flashcards from JSON files in both array and object formats,
error handling for malformed JSON, and validation of required fields.
"""

import json
import os
import tempfile

import pytest

from config import AppConfig
from utils.file_handler import load_flashcards


class TestLoadValidFlashcards:
    """Test loading valid flashcards from JSON files."""

    def test_load_valid_flashcards_array(self):
        """Test loading valid flashcards in array format."""
        with tempfile.TemporaryDirectory() as tmpdir:
            test_file = os.path.join(tmpdir, "test.json")
            data = [
                {
                    "term": "API",
                    "definition": "Application Programming Interface",
                },
                {"term": "CLI", "definition": "Command Line Interface"},
            ]
            with open(test_file, "w") as f:
                json.dump(data, f)

            config = AppConfig(data_dir=tmpdir)
            cards = load_flashcards(config)

            assert len(cards) == 2
            assert cards[0].term == "API"
            assert cards[0].definition == "Application Programming Interface"
            assert cards[1].term == "CLI"

    def test_load_multiple_files(self):
        """Test loading flashcards from multiple JSON files."""
        with tempfile.TemporaryDirectory() as tmpdir:
            file1 = os.path.join(tmpdir, "deck1.json")
            file2 = os.path.join(tmpdir, "deck2.json")

            data1 = [{"term": "term1", "definition": "def1"}]
            data2 = [{"term": "term2", "definition": "def2"}]

            with open(file1, "w") as f:
                json.dump(data1, f)
            with open(file2, "w") as f:
                json.dump(data2, f)

            config = AppConfig(data_dir=tmpdir)
            cards = load_flashcards(config)

            assert len(cards) == 2
            assert cards[0].term == "term1"
            assert cards[1].term == "term2"


class TestLoadInvalidJSON:
    """Test error handling for invalid JSON."""

    def test_load_invalid_json_raises_error(self):
        """Test that malformed JSON raises ValueError."""
        with tempfile.TemporaryDirectory() as tmpdir:
            test_file = os.path.join(tmpdir, "bad.json")
            with open(test_file, "w") as f:
                f.write("{invalid json")

            config = AppConfig(data_dir=tmpdir)
            with pytest.raises(ValueError, match="Malformed JSON"):
                load_flashcards(config)

    def test_load_non_array_json_raises_error(self):
        """Test that non-array JSON raises ValueError."""
        with tempfile.TemporaryDirectory() as tmpdir:
            test_file = os.path.join(tmpdir, "object.json")
            data = {
                "term": "API",
                "definition": "Application Programming Interface",
            }
            with open(test_file, "w") as f:
                json.dump(data, f)

            config = AppConfig(data_dir=tmpdir)
            with pytest.raises(ValueError, match="must be an array"):
                load_flashcards(config)


class TestLoadMissingRequiredFields:
    """Test validation of required fields."""

    def test_load_missing_term_raises_error(self):
        """Test that missing term field raises ValueError."""
        with tempfile.TemporaryDirectory() as tmpdir:
            test_file = os.path.join(tmpdir, "missing_term.json")
            data = [{"definition": "A programming term without a term field"}]
            with open(test_file, "w") as f:
                json.dump(data, f)

            config = AppConfig(data_dir=tmpdir)
            with pytest.raises(ValueError, match="Missing required fields"):
                load_flashcards(config)

    def test_load_missing_definition_raises_error(self):
        """Test that missing definition field raises ValueError."""
        with tempfile.TemporaryDirectory() as tmpdir:
            test_file = os.path.join(tmpdir, "missing_def.json")
            data = [{"term": "API"}]
            with open(test_file, "w") as f:
                json.dump(data, f)

            config = AppConfig(data_dir=tmpdir)
            with pytest.raises(ValueError, match="Missing required fields"):
                load_flashcards(config)

    def test_load_empty_term_raises_error(self):
        """Test that empty term field raises ValueError."""
        with tempfile.TemporaryDirectory() as tmpdir:
            test_file = os.path.join(tmpdir, "empty_term.json")
            data = [{"term": "", "definition": "A definition"}]
            with open(test_file, "w") as f:
                json.dump(data, f)

            config = AppConfig(data_dir=tmpdir)
            with pytest.raises(ValueError, match="cannot be empty"):
                load_flashcards(config)

    def test_load_empty_definition_raises_error(self):
        """Test that empty definition field raises ValueError."""
        with tempfile.TemporaryDirectory() as tmpdir:
            test_file = os.path.join(tmpdir, "empty_def.json")
            data = [{"term": "API", "definition": ""}]
            with open(test_file, "w") as f:
                json.dump(data, f)

            config = AppConfig(data_dir=tmpdir)
            with pytest.raises(ValueError, match="cannot be empty"):
                load_flashcards(config)


class TestLoadErrorHandling:
    """Test error handling for missing directories and files."""

    def test_load_missing_data_directory_raises_error(self):
        """Test that missing data directory raises FileNotFoundError."""
        config = AppConfig(data_dir="/nonexistent/directory")
        with pytest.raises(FileNotFoundError, match="Data directory not found"):
            load_flashcards(config)

    def test_load_no_matching_files_raises_error(self):
        """Test that no matching files raises ValueError."""
        with tempfile.TemporaryDirectory() as tmpdir:
            config = AppConfig(data_dir=tmpdir, file_mask="*.txt")
            with pytest.raises(ValueError, match="No flashcard files found"):
                load_flashcards(config)

    def test_load_unreadable_file_raises_error(self):
        """Test that unreadable file raises ValueError."""
        with tempfile.TemporaryDirectory() as tmpdir:
            test_file = os.path.join(tmpdir, "test.json")
            with open(test_file, "w") as f:
                json.dump([], f)
            os.chmod(test_file, 0o000)

            try:
                config = AppConfig(data_dir=tmpdir)
                with pytest.raises(ValueError, match="Cannot read file"):
                    load_flashcards(config)
            finally:
                os.chmod(test_file, 0o644)
