"""Application configuration management for Flashcard Quizzer.

Manages AppConfig dataclass with defaults, file loading, and
environment variable support.
"""

import json
import os
from dataclasses import dataclass, field
from typing import Dict, Optional


@dataclass
class AppConfig:
    """Application configuration with defaults and file support.

    Attributes:
        data_dir: Directory containing flashcard JSON files.
        file_mask: Glob pattern for flashcard files (e.g., "*.json").
        mode: Default quiz mode (e.g., "sequential", "random", "adaptive").
        styles: Dictionary mapping style keys to ANSI escape codes.
        _file_path: Optional path to a specific flashcard file.
    """

    data_dir: str = "./data"
    file_mask: str = "*.json"
    mode: str = "sequential"
    styles: Dict[str, str] = field(
        default_factory=lambda: {
            "prompt": "\033[94m",  # Blue
            "correct": "\033[92m",  # Green
            "incorrect": "\033[91m",  # Red
            "reset": "\033[0m",  # Reset
            "header": "\033[1;36m",  # Bright cyan
        }
    )
    _file_path: Optional[str] = None

    @classmethod
    def from_file(cls, path: str) -> "AppConfig":
        """Load configuration from JSON file.

        Merges file values with defaults. Missing keys use defaults.

        Args:
            path: Path to config JSON file.

        Returns:
            AppConfig instance with merged values.

        Raises:
            FileNotFoundError: If config file not found.
            ValueError: If JSON is malformed.
        """
        if not os.path.exists(path):
            raise FileNotFoundError(f"Config file not found: {path}")

        try:
            with open(path, "r") as f:
                data = json.load(f)
        except json.JSONDecodeError as e:
            raise ValueError(f"Malformed JSON in config file: {e}")

        # Create default instance to get default styles
        default = cls()
        return cls(
            data_dir=data.get("data_dir", default.data_dir),
            file_mask=data.get("file_mask", default.file_mask),
            mode=data.get("mode", default.mode),
            styles=data.get("styles", default.styles),
        )

    @classmethod
    def from_env(cls) -> "AppConfig":
        """Load configuration from environment variables.

        Reads FLASHCARD_DATA_DIR, FLASHCARD_FILE_MASK, FLASHCARD_MODE.
        Uses defaults for unset variables.

        Returns:
            AppConfig instance with environment values.
        """
        return cls(
            data_dir=os.getenv("FLASHCARD_DATA_DIR", cls.data_dir),
            file_mask=os.getenv("FLASHCARD_FILE_MASK", cls.file_mask),
            mode=os.getenv("FLASHCARD_MODE", cls.mode),
        )

    def save_to_file(self, path: str) -> None:
        """Save configuration to JSON file.

        Args:
            path: Path to write config JSON file.

        Raises:
            IOError: If unable to write file.
        """
        try:
            with open(path, "w") as f:
                json.dump(
                    {
                        "data_dir": self.data_dir,
                        "file_mask": self.file_mask,
                        "mode": self.mode,
                        "styles": self.styles,
                    },
                    f,
                    indent=2,
                )
        except IOError as e:
            raise IOError(f"Failed to save config: {e}")

    def get_style(self, style_key: str) -> str:
        """Get ANSI escape code for a style key.

        Args:
            style_key: Style key (e.g., "prompt", "correct").

        Returns:
            ANSI escape sequence string.

        Raises:
            KeyError: If style_key not found in styles.
        """
        if style_key not in self.styles:
            raise KeyError(f"Style key not found: {style_key}")
        return self.styles[style_key]

    def merge(self, other: "AppConfig") -> "AppConfig":
        """Merge another config, with other taking precedence.

        Args:
            other: Another AppConfig instance to merge.

        Returns:
            New merged AppConfig instance.
        """
        return AppConfig(
            data_dir=other.data_dir,
            file_mask=other.file_mask,
            mode=other.mode,
            styles={**self.styles, **other.styles},
        )
