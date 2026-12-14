"""Tests for TerminalPresenter terminal output and styling.

Tests display methods, style application, and user input handling.
"""

from io import StringIO
from unittest.mock import patch

from config import AppConfig
from models import Flashcard, QuizResult
from presentation import TerminalPresenter


class TestTerminalPresenterInitialization:
    """Test TerminalPresenter initialization."""

    def test_initialization_with_config(self):
        """Test presenter initializes with AppConfig."""
        config = AppConfig()
        presenter = TerminalPresenter(config)
        assert presenter.config is config


class TestTerminalPresenterApplyStyle:
    """Test style application logic."""

    def test_apply_style_valid_key(self):
        """Test applying valid style key."""
        config = AppConfig()
        presenter = TerminalPresenter(config)
        result = presenter._apply_style("Test", "prompt")
        assert "Test" in result
        assert "\033[94m" in result  # Blue color
        assert "\033[0m" in result  # Reset

    def test_apply_style_invalid_key_returns_text(self):
        """Test applying invalid style returns unmodified text."""
        config = AppConfig()
        presenter = TerminalPresenter(config)
        result = presenter._apply_style("Test", "invalid_key")
        assert result == "Test"

    def test_apply_style_uses_reset_code(self):
        """Test that style application includes reset code."""
        config = AppConfig()
        presenter = TerminalPresenter(config)
        result = presenter._apply_style("Text", "correct")
        reset = config.get_style("reset")
        assert reset in result


class TestTerminalPresenterDisplay:
    """Test display methods."""

    def test_display_card_with_numbers(self, capsys):
        """Test displaying card with card numbers."""
        config = AppConfig()
        presenter = TerminalPresenter(config)
        card = Flashcard("API", "Application Programming Interface")

        presenter.display_card(card, card_number=1, total_cards=10)

        captured = capsys.readouterr()
        assert "Card 1/10" in captured.out
        assert "Application Programming Interface" in captured.out

    def test_display_card_without_numbers(self, capsys):
        """Test displaying card without card numbers."""
        config = AppConfig()
        presenter = TerminalPresenter(config)
        card = Flashcard("DNS", "Domain Name System")

        presenter.display_card(card)

        captured = capsys.readouterr()
        assert "Domain Name System" in captured.out

    def test_display_error_message(self, capsys):
        """Test displaying error message."""
        config = AppConfig()
        presenter = TerminalPresenter(config)

        presenter.display_error("Test error message")

        captured = capsys.readouterr()
        assert "Error: Test error message" in captured.out

    def test_display_message_with_style(self, capsys):
        """Test displaying message with custom style."""
        config = AppConfig()
        presenter = TerminalPresenter(config)

        presenter.display_message("Test message", style_key="correct")

        captured = capsys.readouterr()
        assert "Test message" in captured.out

    def test_display_result_with_score(self, capsys):
        """Test displaying quiz results."""
        config = AppConfig()
        presenter = TerminalPresenter(config)
        result = QuizResult(score=8, total=10, duration_seconds=120.5, missed_cards=[])

        presenter.display_result(result)

        captured = capsys.readouterr()
        assert "8/10" in captured.out
        assert "80.0%" in captured.out
        assert "120.5" in captured.out

    def test_display_result_with_missed_cards(self, capsys):
        """Test displaying results with missed cards."""
        config = AppConfig()
        presenter = TerminalPresenter(config)
        missed_card = Flashcard("TCP", "Transmission Control Protocol")
        result = QuizResult(
            score=5,
            total=10,
            duration_seconds=100.0,
            missed_cards=[missed_card],
        )

        presenter.display_result(result)

        captured = capsys.readouterr()
        assert "Missed Cards" in captured.out
        assert "TCP" in captured.out
        assert "Transmission Control Protocol" in captured.out


class TestTerminalPresenterInput:
    """Test user input handling."""

    def test_get_user_input_normal(self):
        """Test getting normal user input."""
        config = AppConfig()
        presenter = TerminalPresenter(config)

        with patch("builtins.input", return_value="test input"):
            result = presenter.get_user_input("Enter: ")
            assert result == "test input"

    def test_get_user_input_strips_whitespace(self):
        """Test that input is stripped of whitespace."""
        config = AppConfig()
        presenter = TerminalPresenter(config)

        with patch("builtins.input", return_value="  spaced  "):
            result = presenter.get_user_input()
            assert result == "spaced"

    def test_get_user_input_handles_eof(self):
        """Test handling EOF returns empty string."""
        config = AppConfig()
        presenter = TerminalPresenter(config)

        with patch("builtins.input", side_effect=EOFError):
            result = presenter.get_user_input()
            assert result == ""

    def test_prompt_yes_no_accepts_yes(self):
        """Test yes/no prompt accepting 'yes'."""
        config = AppConfig()
        presenter = TerminalPresenter(config)

        with patch("builtins.input", return_value="yes"):
            result = presenter.prompt_yes_no("Continue?")
            assert result is True

    def test_prompt_yes_no_accepts_no(self):
        """Test yes/no prompt accepting 'no'."""
        config = AppConfig()
        presenter = TerminalPresenter(config)

        with patch("builtins.input", return_value="n"):
            result = presenter.prompt_yes_no("Continue?")
            assert result is False

    def test_prompt_yes_no_case_insensitive(self):
        """Test yes/no prompt is case insensitive."""
        config = AppConfig()
        presenter = TerminalPresenter(config)

        with patch("builtins.input", return_value="Y"):
            result = presenter.prompt_yes_no("Continue?")
            assert result is True

    def test_prompt_yes_no_invalid_then_valid(self):
        """Test yes/no prompt retries on invalid input."""
        config = AppConfig()
        presenter = TerminalPresenter(config)

        with patch("builtins.input", side_effect=["maybe", "yes"]):
            result = presenter.prompt_yes_no("Continue?")
            assert result is True


class TestTerminalPresenterPrintStyled:
    """Test styled print method."""

    def test_print_styled_basic(self, capsys):
        """Test printing styled text."""
        config = AppConfig()
        presenter = TerminalPresenter(config)

        presenter._print_styled("Hello", "prompt")

        captured = capsys.readouterr()
        assert "Hello" in captured.out

    def test_print_styled_custom_end(self, capsys):
        """Test printing with custom end character."""
        config = AppConfig()
        presenter = TerminalPresenter(config)

        presenter._print_styled("Text", "prompt", end="")

        captured = capsys.readouterr()
        assert "Text" in captured.out
        assert not captured.out.endswith("\n")

    def test_print_styled_to_file(self):
        """Test printing styled text to custom file."""
        config = AppConfig()
        presenter = TerminalPresenter(config)
        output = StringIO()

        presenter._print_styled("Test", "prompt", file=output)

        output.seek(0)
        content = output.read()
        assert "Test" in content


class TestTerminalPresenterClearScreen:
    """Test clear screen method."""

    @patch("os.system")
    def test_clear_screen_on_unix(self, mock_system):
        """Test clear screen on Unix systems."""
        config = AppConfig()
        presenter = TerminalPresenter(config)

        with patch("os.name", "posix"):
            presenter.clear_screen()
            mock_system.assert_called()

    def test_clear_screen_handles_errors(self):
        """Test clear screen handles exceptions gracefully."""
        config = AppConfig()
        presenter = TerminalPresenter(config)

        with patch("os.system", side_effect=Exception):
            # Should not raise
            presenter.clear_screen()


class TestTerminalPresenterEdgeCases:
    """Test edge cases and special scenarios."""

    def test_display_result_zero_total(self, capsys):
        """Test displaying result with zero total (edge case)."""
        config = AppConfig()
        presenter = TerminalPresenter(config)
        result = QuizResult(score=0, total=0, duration_seconds=0.0, missed_cards=[])

        presenter.display_result(result)

        captured = capsys.readouterr()
        assert "0/0" in captured.out

    def test_display_card_with_special_characters(self, capsys):
        """Test displaying card with special characters."""
        config = AppConfig()
        presenter = TerminalPresenter(config)
        card = Flashcard("C++", "C++ Programming Language™")

        presenter.display_card(card)

        captured = capsys.readouterr()
        assert "C++" in captured.out
