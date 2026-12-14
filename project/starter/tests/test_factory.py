"""Tests for QuizModeFactory implementation.

Tests mode registration, creation, retrieval, and error handling.
"""

import pytest

from quiz.base import QuizMode
from quiz.factory import QuizModeFactory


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


class TestQuizModeFactoryRegistration:
    """Test mode registration."""

    def setup_method(self):
        """Clear factory before each test."""
        QuizModeFactory.MODES.clear()

    def test_register_single_mode(self):
        """Test registering a single mode."""
        QuizModeFactory.register("test", MockQuizMode)
        assert QuizModeFactory.is_registered("test")
        assert "test" in QuizModeFactory.available_modes()

    def test_register_multiple_modes(self):
        """Test registering multiple modes."""
        QuizModeFactory.register("mode1", MockQuizMode)
        QuizModeFactory.register("mode2", AnotherMockMode)
        assert len(QuizModeFactory.available_modes()) == 2
        assert "mode1" in QuizModeFactory.available_modes()
        assert "mode2" in QuizModeFactory.available_modes()

    def test_register_empty_name_raises_error(self):
        """Test registering with empty name raises ValueError."""
        with pytest.raises(ValueError, match="Mode name cannot be empty"):
            QuizModeFactory.register("", MockQuizMode)

    def test_register_duplicate_raises_error(self):
        """Test registering duplicate mode raises ValueError."""
        QuizModeFactory.register("test", MockQuizMode)
        with pytest.raises(ValueError, match="Mode already registered"):
            QuizModeFactory.register("test", AnotherMockMode)

    def test_available_modes_sorted(self):
        """Test available modes are returned sorted."""
        QuizModeFactory.register("zebra", MockQuizMode)
        QuizModeFactory.register("alpha", MockQuizMode)
        QuizModeFactory.register("beta", MockQuizMode)
        modes = QuizModeFactory.available_modes()
        assert modes == ["alpha", "beta", "zebra"]

    def test_is_registered_true(self):
        """Test is_registered returns True for registered mode."""
        QuizModeFactory.register("test", MockQuizMode)
        assert QuizModeFactory.is_registered("test") is True

    def test_is_registered_false(self):
        """Test is_registered returns False for unregistered mode."""
        assert QuizModeFactory.is_registered("nonexistent") is False


class TestQuizModeFactoryCreation:
    """Test mode creation."""

    def setup_method(self):
        """Clear factory and register modes before each test."""
        QuizModeFactory.MODES.clear()
        QuizModeFactory.register("test", MockQuizMode)
        QuizModeFactory.register("another", AnotherMockMode)

    def test_create_registered_mode(self):
        """Test creating a registered mode returns instance."""
        mode = QuizModeFactory.create("test")
        assert isinstance(mode, MockQuizMode)
        assert isinstance(mode, QuizMode)

    def test_create_different_modes(self):
        """Test creating different modes returns correct types."""
        mode1 = QuizModeFactory.create("test")
        mode2 = QuizModeFactory.create("another")
        assert isinstance(mode1, MockQuizMode)
        assert isinstance(mode2, AnotherMockMode)
        assert type(mode1) is not type(mode2)

    def test_create_unregistered_mode_raises_error(self):
        """Test creating unregistered mode raises ValueError."""
        with pytest.raises(ValueError, match="Unknown quiz mode"):
            QuizModeFactory.create("nonexistent")

    def test_create_error_message_includes_available(self):
        """Test error message includes list of available modes."""
        try:
            QuizModeFactory.create("invalid")
        except ValueError as e:
            error_msg = str(e)
            assert "another" in error_msg
            assert "test" in error_msg

    def test_create_empty_name_raises_error(self):
        """Test creating mode with empty name raises ValueError."""
        with pytest.raises(ValueError, match="Mode name cannot be empty"):
            QuizModeFactory.create("")

    def test_create_none_name_raises_error(self):
        """Test creating mode with None name raises error."""
        with pytest.raises((ValueError, TypeError)):
            QuizModeFactory.create(None)


class TestQuizModeFactoryUnregistration:
    """Test mode unregistration."""

    def setup_method(self):
        """Clear factory and register modes before each test."""
        QuizModeFactory.MODES.clear()
        QuizModeFactory.register("test", MockQuizMode)

    def test_unregister_registered_mode(self):
        """Test unregistering a registered mode."""
        assert QuizModeFactory.is_registered("test")
        QuizModeFactory.unregister("test")
        assert not QuizModeFactory.is_registered("test")

    def test_unregister_nonexistent_raises_error(self):
        """Test unregistering nonexistent mode raises ValueError."""
        with pytest.raises(ValueError, match="Mode not registered"):
            QuizModeFactory.unregister("nonexistent")

    def test_cannot_create_after_unregister(self):
        """Test cannot create mode after unregistering."""
        QuizModeFactory.unregister("test")
        with pytest.raises(ValueError, match="Unknown quiz mode"):
            QuizModeFactory.create("test")


class TestQuizModeFactoryIntegration:
    """Test factory integration scenarios."""

    def setup_method(self):
        """Clear factory before each test."""
        QuizModeFactory.MODES.clear()

    def test_full_lifecycle(self):
        """Test full registration, creation, unregistration cycle."""
        # Register
        QuizModeFactory.register("quiz", MockQuizMode)
        assert QuizModeFactory.is_registered("quiz")

        # Create
        mode = QuizModeFactory.create("quiz")
        assert isinstance(mode, MockQuizMode)

        # Unregister
        QuizModeFactory.unregister("quiz")
        assert not QuizModeFactory.is_registered("quiz")

    def test_multiple_instances_independent(self):
        """Test creating multiple instances are independent."""
        QuizModeFactory.register("test", MockQuizMode)
        mode1 = QuizModeFactory.create("test")
        mode2 = QuizModeFactory.create("test")
        assert mode1 is not mode2
        assert type(mode1) is type(mode2)

    def test_clear_all_modes(self):
        """Test clearing all registered modes."""
        QuizModeFactory.register("mode1", MockQuizMode)
        QuizModeFactory.register("mode2", AnotherMockMode)
        assert len(QuizModeFactory.available_modes()) == 2

        QuizModeFactory.MODES.clear()
        assert len(QuizModeFactory.available_modes()) == 0
