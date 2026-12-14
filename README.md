# Flashcard Quizzer

A command-line tool for efficient learning through interactive flashcard quizzing. Load questions from JSON files and practice in three modes: sequential (original order), random (shuffled), or adaptive (focusing on weak areas).

## Features

- **Multiple Quiz Modes**
  - **Sequential**: Answer flashcards in original order. Ideal for progressive learning.
  - **Random**: Shuffled card order for variety and preventing pattern memorization.
  - **Adaptive**: Missed questions re-added to the queue for repeated practice, reinforcing weak areas.

- **Flexible Data Input**
  - Load from specific files: `--file data/glossary.json`
  - Load from directories: `--data-dir ./my-decks`
  - Use glob patterns: `--mask "*.json"`
  - Supports both JSON formats:
    - Array format: `[{"term": "...", "definition": "..."}, ...]`
    - Object format: `{"cards": [{"term": "...", "definition": "..."}, ...]}`

- **Professional Output**
  - Config-driven ANSI color styling for terminal output
  - Case-insensitive answer matching with whitespace tolerance
  - Quiz results showing score, duration, and list of missed cards
  - Clean error messages for malformed input

- **Code Quality**
  - Full type hints and comprehensive docstrings
  - 160 passing unit tests (>80% coverage)
  - Zero linting errors (Black, flake8, mypy all pass)
  - Security hardening: ANSI escape sequence sanitization
  - Design patterns: Strategy (quiz modes), Factory (mode creation)

## Architecture
The design for this project can be seen in this file project/starter/ARCHITECTURE.md. It contains a description and diagrams that document the design of the Flashcard Quizzer Application.

## Getting Started

Instructions for getting a copy of the project running on your local machine.

### Dependencies

- Python 3.7 or higher
- No runtime dependencies (the application uses the standard library only)
- Development dependencies (optional, for testing/linting), listed in `requirements.txt`:

```
pytest, pytest-cov      # testing and coverage
black, flake8, isort    # formatting and linting
mypy                    # type checking
```

### Installation

1. Clone or download the project and move into the starter directory:
   ```bash
   cd project/starter
   ```

2. (Optional) Create and activate a virtual environment:
   ```bash
   python -m venv .venv
   source .venv/bin/activate
   ```

3. Install development dependencies (optional, for testing/linting):
   ```bash
   python -m pip install -r requirements.txt
   ```

4. Verify the install by running the app:
   ```bash
   python main.py --help
   ```

## Usage

### Quick Start

```bash
# Run with default settings (sequential mode, data/ directory)
python main.py

# Show help and available options
python main.py --help
```

### Examples

**Load a specific file in sequential mode:**
```bash
python main.py --mode sequential --file data/glossary.json
```

**Run adaptive mode on a specific deck:**
```bash
python main.py -m adaptive -f data/python_basics.json
```

**Load all JSON files from a custom directory:**
```bash
python main.py --data-dir ./my-decks
```

**Load specific files matching a pattern:**
```bash
python main.py --data-dir ./decks --mask "week*.json"
```

**Random mode with verbose output:**
```bash
python main.py -m random
```

### Command-Line Options

```
-f, --file FILE              Load a specific flashcard JSON file
-d, --data-dir DIR          Directory containing flashcard files (default: ./data)
--mask PATTERN              Glob pattern for flashcard files (default: *.json)
-m, --mode MODE             Quiz mode: sequential, random, or adaptive (default: sequential)
-h, --help                  Show help message with examples
```

## JSON Format

The application supports two JSON formats for flashcard decks:

**Format 1: Array of Objects**
```json
[
  {"term": "API", "definition": "Application Programming Interface"},
  {"term": "CLI", "definition": "Command-Line Interface"},
  {"term": "JSON", "definition": "JavaScript Object Notation"}
]
```

**Format 2: Object with Cards Array**
```json
{
  "cards": [
    {"term": "API", "definition": "Application Programming Interface"},
    {"term": "CLI", "definition": "Command-Line Interface"},
    {"term": "JSON", "definition": "JavaScript Object Notation"}
  ]
}
```

Both formats must have `term` and `definition` fields in each card. Missing or empty fields will be rejected with a clear error message.

## Testing

Run the automated tests from `project/starter`:

```bash
# Run all tests
python -m pytest

# Run with coverage report
python -m pytest --cov=. --cov-report=html

# Run specific test file
python -m pytest tests/test_acronym_mode.py -v

# Run tests matching a pattern
python -m pytest -k "test_check_answer" -v
```

### Break Down Tests

| Test file | What it verifies |
|-----------|------------------|
| `tests/test_config.py` | Configuration defaults, paths and ANSI style settings |
| `tests/test_flashcard_loader.py` | JSON loading, both deck formats, validation and malformed-input errors |
| `tests/test_quiz_modes.py` | Shared behavior of the quiz modes (scoring, case-insensitive matching) |
| `tests/test_random_drill.py` | Random mode shuffles cards while keeping every card |
| `tests/test_acronym_mode.py` | Term/acronym question and answer checking |
| `tests/test_definition_mode.py` | Definition question and answer checking |
| `tests/test_factory.py` | `QuizModeFactory` creates and registers modes, rejects unknown modes |
| `tests/test_presentation.py` | Terminal output, colors and ANSI sanitization |
| `tests/test_integration.py` | End-to-end flow from loading a deck to quiz results |

## Project Instructions

Deliverables for this project:

1. **Working application**: a CLI flashcard quizzer extending the starter code with at least three meaningful features (sequential, random and adaptive modes).
2. **Architecture documentation**: `ARCHITECTURE.md` with the design description and diagrams.
3. **Design patterns**: Strategy and Factory patterns, documented in `docs/design_patterns.md`.
4. **AI collaboration log**: `docs/ai_edit_log.md`, with examples of AI-generated code you evaluated, modified, and rejected or replaced.
5. **Code quality**: PEP 8 compliance, passing linting and type checks, docstrings, error handling and input validation.
6. **Tests**: a passing automated test suite.
7. **Project report**: complete `docs/report_template.md`.

## Code Quality Checks

The project meets professional code quality standards:

```bash
# Code formatting check (Black)
python -m black --check .

# Linting check (flake8)
python -m flake8 .

# Type checking (mypy)
python -m mypy .
```

All checks should pass with 0 errors/warnings.

## Project Structure

```
flashcard-quizzer/
├── main.py                      # CLI entry point
├── config.py                    # Configuration management
├── models.py                    # Domain data structures
├── presentation.py              # Terminal output handling
├── quiz/
│   ├── base.py                 # Abstract QuizMode interface
│   ├── sequential_mode.py       # Original order mode
│   ├── random_mode.py           # Shuffled order mode
│   ├── adaptive_mode.py         # Reinforcement mode
│   └── factory.py               # Mode instantiation
├── utils/
│   └── file_handler.py          # JSON loading and validation
├── data/
│   ├── glossary.json            # Sample deck (array format)
│   └── python_basics.json       # Sample deck (object format)
├── tests/                       # Comprehensive test suite (160 tests)
├── docs/
│   ├── ai_edit_log.md          # AI collaboration log
│   ├── design_patterns.md      # Pattern documentation
│   └── report_template.md      # Project report
├── .flake8                      # Flake8 configuration
└── requirements.txt             # Development dependencies
```

## Design Patterns

The application demonstrates professional software architecture:

- **Strategy Pattern**: Each quiz mode (sequential, random, adaptive) implements the same `QuizMode` interface, allowing runtime selection without conditionals.

- **Factory Pattern**: `QuizModeFactory` encapsulates mode instantiation, enabling new modes to be added without modifying `main.py`.

- **Configuration as Data**: Settings (colors, paths, mode) come from configuration, not hardcoded in code.

## Development

### Adding a New Quiz Mode

1. Create a new file in `quiz/` (e.g., `spaced_mode.py`)
2. Extend `QuizMode` abstract base class
3. Implement the `run()` method with your algorithm
4. Register in `main.py`: `QuizModeFactory.register("spaced", SpacedMode)`
5. Add tests in `tests/`
6. The mode is now available via `--mode spaced`

### Customizing Colors

Edit the `styles` section in `config.py` to change ANSI color codes:
```python
"prompt": "\033[94m",      # Blue
"correct": "\033[92m",     # Green
"incorrect": "\033[91m",   # Red
"reset": "\033[0m",        # Reset
"header": "\033[1;36m",    # Bright cyan
```

## Troubleshooting

**Error: "Data directory not found"**
- Check that the directory exists and the path is correct
- Use `python main.py --help` to see the default data directory

**Error: "No flashcard files found"**
- Verify JSON files are in the specified directory
- Check the glob pattern matches your files (default: `*.json`)

**Error: "Malformed JSON"**
- Check JSON file syntax (valid brackets, quotes)
- Ensure each card has both `term` and `definition` fields
- Use a JSON validator tool to check syntax

**Type checker or linter errors**
- Run formatting first: `python -m black --line-length 88 .`
- Then fix linting: check flake8 output for specific issues
- Finally check types: `python -m mypy .` will show detailed type errors

## Documentation

- **AI Interaction Log**: See `docs/ai_edit_log.md` for detailed examples of AI-assisted development
- **Final Project Report**: See `docs/report_template.md` for project overview and learning outcomes
- **Design Patterns**: See `docs/design_patterns.md` for architecture patterns used

## Built With

* [Python](https://www.python.org/) - Language and standard library (argparse, json, glob)
* [pytest](https://pytest.org/) - Testing framework
* [Black](https://black.readthedocs.io/) - Code formatter
* [flake8](https://flake8.pycqa.org/) - Linter
* [mypy](https://mypy-lang.org/) - Static type checker

## License

[License](../../LICENSE.txt)
