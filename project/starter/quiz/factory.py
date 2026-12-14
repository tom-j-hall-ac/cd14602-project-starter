"""Factory pattern for quiz mode instantiation.

Encapsulates mode selection logic and provides informative error
messages for invalid modes.
"""

from typing import Dict, List, Type

from quiz.base import QuizMode


class QuizModeFactory:
    """Factory for creating quiz mode instances.

    Implements Factory pattern to encapsulate mode creation logic
    and enable Open/Closed principle: add modes without changing
    main.py.
    """

    MODES: Dict[str, Type[QuizMode]] = {}

    @staticmethod
    def create(mode_name: str) -> QuizMode:
        """Create a quiz mode by name.

        Args:
            mode_name: Mode name (key in MODES dict).

        Returns:
            QuizMode instance.

        Raises:
            ValueError: If mode_name not found with available modes listed.
        """
        if not mode_name:
            raise ValueError("Mode name cannot be empty")

        if mode_name not in QuizModeFactory.MODES:
            available = ", ".join(QuizModeFactory.available_modes())
            raise ValueError(
                f"Unknown quiz mode: {mode_name}\n" f"Available modes: {available}"
            )

        mode_class = QuizModeFactory.MODES[mode_name]
        return mode_class()

    @staticmethod
    def register(mode_name: str, mode_class: Type[QuizMode]) -> None:
        """Register a quiz mode in the factory.

        Args:
            mode_name: Name to register mode under.
            mode_class: Class implementing QuizMode.

        Raises:
            ValueError: If mode_name already registered or invalid.
        """
        if not mode_name:
            raise ValueError("Mode name cannot be empty")
        if mode_name in QuizModeFactory.MODES:
            raise ValueError(f"Mode already registered: {mode_name}")

        QuizModeFactory.MODES[mode_name] = mode_class

    @staticmethod
    def available_modes() -> List[str]:
        """Get list of available mode names.

        Returns:
            Sorted list of registered mode names.
        """
        return sorted(QuizModeFactory.MODES.keys())

    @staticmethod
    def is_registered(mode_name: str) -> bool:
        """Check if a mode is registered.

        Args:
            mode_name: Mode name to check.

        Returns:
            True if mode is registered, False otherwise.
        """
        return mode_name in QuizModeFactory.MODES

    @staticmethod
    def unregister(mode_name: str) -> None:
        """Unregister a quiz mode (useful for testing).

        Args:
            mode_name: Mode name to unregister.

        Raises:
            ValueError: If mode not registered.
        """
        if mode_name not in QuizModeFactory.MODES:
            raise ValueError(f"Mode not registered: {mode_name}")
        del QuizModeFactory.MODES[mode_name]
