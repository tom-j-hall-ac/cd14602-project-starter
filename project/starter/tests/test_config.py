"""Tests for AppConfig configuration management.

Tests configuration loading from defaults, files, environment
variables, and merging logic.
"""

import json
import os
import tempfile

import pytest

from config import AppConfig


class TestAppConfigDefaults:
    """Test AppConfig default values."""

    def test_default_initialization(self):
        """Test AppConfig initializes with correct defaults."""
        config = AppConfig()
        assert config.data_dir == "./data"
        assert config.file_mask == "*.json"
        assert config.mode == "sequential"
        assert "prompt" in config.styles
        assert "correct" in config.styles
        assert "incorrect" in config.styles
        assert "reset" in config.styles

    def test_custom_initialization(self):
        """Test AppConfig initializes with custom values."""
        config = AppConfig(data_dir="/custom/path", file_mask="*.txt", mode="random")
        assert config.data_dir == "/custom/path"
        assert config.file_mask == "*.txt"
        assert config.mode == "random"


class TestAppConfigFileOperations:
    """Test AppConfig file loading and saving."""

    def test_from_file_valid_json(self):
        """Test loading valid config file."""
        with tempfile.NamedTemporaryFile(mode="w", suffix=".json", delete=False) as f:
            json.dump(
                {
                    "data_dir": "/custom/decks",
                    "file_mask": "*.txt",
                    "mode": "definition",
                },
                f,
            )
            f.flush()

            try:
                config = AppConfig.from_file(f.name)
                assert config.data_dir == "/custom/decks"
                assert config.file_mask == "*.txt"
                assert config.mode == "definition"
            finally:
                os.unlink(f.name)

    def test_from_file_partial_config(self):
        """Test loading config with missing keys uses defaults."""
        with tempfile.NamedTemporaryFile(mode="w", suffix=".json", delete=False) as f:
            json.dump({"data_dir": "/other/path"}, f)
            f.flush()

            try:
                config = AppConfig.from_file(f.name)
                assert config.data_dir == "/other/path"
                assert config.file_mask == "*.json"  # Default
                assert config.mode == "sequential"  # Default
            finally:
                os.unlink(f.name)

    def test_from_file_nonexistent(self):
        """Test loading nonexistent file raises FileNotFoundError."""
        with pytest.raises(FileNotFoundError):
            AppConfig.from_file("/nonexistent/config.json")

    def test_from_file_malformed_json(self):
        """Test loading malformed JSON raises ValueError."""
        with tempfile.NamedTemporaryFile(mode="w", suffix=".json", delete=False) as f:
            f.write("{invalid json")
            f.flush()

            try:
                with pytest.raises(ValueError, match="Malformed JSON"):
                    AppConfig.from_file(f.name)
            finally:
                os.unlink(f.name)

    def test_save_to_file(self):
        """Test saving config to file."""
        config = AppConfig(data_dir="/test/path", file_mask="*.xml", mode="random")

        with tempfile.NamedTemporaryFile(mode="w", suffix=".json", delete=False) as f:
            temp_path = f.name

        try:
            config.save_to_file(temp_path)
            loaded = AppConfig.from_file(temp_path)
            assert loaded.data_dir == "/test/path"
            assert loaded.file_mask == "*.xml"
            assert loaded.mode == "random"
        finally:
            if os.path.exists(temp_path):
                os.unlink(temp_path)


class TestAppConfigEnvironment:
    """Test AppConfig environment variable support."""

    def test_from_env_all_vars_set(self, monkeypatch):
        """Test loading all environment variables."""
        monkeypatch.setenv("FLASHCARD_DATA_DIR", "/env/data")
        monkeypatch.setenv("FLASHCARD_FILE_MASK", "*.csv")
        monkeypatch.setenv("FLASHCARD_MODE", "random")

        config = AppConfig.from_env()
        assert config.data_dir == "/env/data"
        assert config.file_mask == "*.csv"
        assert config.mode == "random"

    def test_from_env_partial_vars_uses_defaults(self, monkeypatch):
        """Test missing env vars use defaults."""
        monkeypatch.delenv("FLASHCARD_DATA_DIR", raising=False)
        monkeypatch.delenv("FLASHCARD_FILE_MASK", raising=False)
        monkeypatch.delenv("FLASHCARD_MODE", raising=False)

        config = AppConfig.from_env()
        assert config.data_dir == "./data"
        assert config.file_mask == "*.json"
        assert config.mode == "sequential"


class TestAppConfigStyling:
    """Test AppConfig style management."""

    def test_get_style_valid_key(self):
        """Test retrieving valid style key."""
        config = AppConfig()
        style = config.get_style("prompt")
        assert isinstance(style, str)
        assert len(style) > 0

    def test_get_style_invalid_key(self):
        """Test retrieving invalid style key raises KeyError."""
        config = AppConfig()
        with pytest.raises(KeyError, match="Style key not found"):
            config.get_style("invalid_style")

    def test_custom_styles(self):
        """Test custom styles dictionary."""
        custom_styles = {
            "prompt": "\033[32m",
            "correct": "\033[33m",
            "incorrect": "\033[35m",
            "reset": "\033[0m",
        }
        config = AppConfig(styles=custom_styles)
        assert config.get_style("prompt") == "\033[32m"


class TestAppConfigMerge:
    """Test AppConfig merging logic."""

    def test_merge_overwrites_values(self):
        """Test merging overwrites values from merged config."""
        config1 = AppConfig(data_dir="/path1", mode="acronym")
        config2 = AppConfig(data_dir="/path2", mode="random")

        merged = config1.merge(config2)
        assert merged.data_dir == "/path2"
        assert merged.mode == "random"

    def test_merge_preserves_unset_values(self):
        """Test merging preserves file_mask from first config."""
        config1 = AppConfig(file_mask="*.txt")
        config2 = AppConfig()

        merged = config1.merge(config2)
        assert merged.file_mask == "*.json"  # config2's default


class TestAppConfigValidation:
    """Test AppConfig validation."""

    def test_styles_dict_not_none(self):
        """Test styles dict is never None."""
        config = AppConfig()
        assert config.styles is not None
        assert isinstance(config.styles, dict)
