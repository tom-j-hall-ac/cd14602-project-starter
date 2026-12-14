# Flashcard Quizzer Architecture

**Last Updated:** 2026-12-10  
**Version:** 2.0 (Aligned with AI-Request-7 specification)

---

## Overview

The Flashcard Quizzer is a command-line application for learning flashcards with spaced repetition. It uses design patterns (Strategy and Factory) to support multiple quiz modes with different card ordering strategies.

---

## Project Structure

```
project/starter/
├── main.py                 # CLI entry point, argument parsing, orchestration
├── config.py              # Configuration management (AppConfig dataclass)
├── models.py              # Domain models (Flashcard, QuizResult, QuizStats)
├── presentation.py        # Terminal UI and output formatting
│
├── quiz/                  # Quiz mode implementations (Strategy pattern)
│   ├── __init__.py
│   ├── base.py           # QuizMode abstract base class
│   ├── factory.py        # QuizModeFactory (Factory pattern)
│   ├── sequential_mode.py # Present cards in original order
│   ├── random_mode.py     # Shuffle card order
│   ├── adaptive_mode.py   # Re-queue incorrect cards for practice
│   ├── acronym_mode.py    # [Legacy] Content-based: show definition, ask for acronym
│   ├── definition_mode.py # [Legacy] Content-based: show acronym, ask for definition
│   └── random_drill.py    # [Legacy] Content-based: mix question types
│
├── utils/                # Helper modules
│   ├── __init__.py
│   └── file_handler.py   # JSON loading and validation
│
├── data/                 # Flashcard decks (JSON)
│   ├── glossary.json
│   └── python_basics.json
│
├── tests/               # Unit and integration tests
│   ├── test_flashcard_loader.py      # Loader and validation tests
│   ├── test_quiz_modes.py            # Factory and mode behavior tests
│   ├── test_integration.py           # Full session integration tests
│   ├── test_config.py
│   ├── test_presentation.py
│   ├── test_factory.py
│   ├── test_acronym_mode.py
│   ├── test_definition_mode.py
│   └── test_random_drill.py
│
├── docs/
│   ├── ai_edit_log.md         # AI collaboration log
│   ├── report_template.md     # Final report template
│   └── design_patterns.md     # Design pattern documentation
│
├── requirements.txt
├── CLAUDE.md              # Claude AI configuration
└── ARCHITECTURE.md        # This file
```

---

## Core Components

### 1. Entry Point (`main.py`)

**Responsibilities:**
- Parse command-line arguments (--mode, --data-dir, --mask)
- Load configuration
- Instantiate the appropriate quiz mode via factory
- Orchestrate the quiz flow
- Display results to user

**Key Functions:**
- `main()` - Entry point with error handling
- `_parse_arguments()` - Parse CLI flags
- `_get_flashcards()` - Load cards from files
- `_create_quiz_mode()` - Use factory to create mode
- `_run_quiz()` - Execute quiz with mode
- `_register_modes()` - Register available modes with factory

---

### 2. Configuration (`config.py`)

**Purpose:** Centralized configuration management

**AppConfig Dataclass:**
```python
@dataclass
class AppConfig:
    data_dir: str = "./data"           # Where to load flashcard files
    file_mask: str = "*.json"          # Glob pattern for files
    mode: str = "sequential"           # Default quiz mode
    styles: Dict[str, str] = {...}    # ANSI color codes
```

**Features:**
- Load from file: `AppConfig.from_file(path)`
- Load from environment: `AppConfig.from_env()`
- Save to file: `config.save_to_file(path)`
- Get ANSI styles: `config.get_style(key)`

---

### 3. Data Models (`models.py`)

**Flashcard** - Single card representation
- `term: str` - The acronym or main concept
- `definition: str` - Full definition or description

**QuizResult** - Quiz session results
- `score: int` - Correct answers
- `total: int` - Total questions
- `duration_seconds: float` - Time taken
- `missed_cards: List[Flashcard]` - Cards answered incorrectly

**QuizStats** - Statistics summary
- `total_questions: int`
- `correct_answers: int`
- `incorrect_answers: int`
- `accuracy_percentage: float`

All models include validation in `__post_init__()`.

---

### 4. Data Loading (`utils/file_handler.py`)

**Purpose:** Load and validate flashcard JSON files

**Key Function:** `load_flashcards(config: AppConfig) -> List[Flashcard]`

**Supported Formats:**
- Array format: `[{"term": "...", "definition": "..."}]`
- Object format: `{"cards": [...]}`

**Error Handling:**
- Malformed JSON → `ValueError` with file location
- Missing files → `FileNotFoundError`
- Missing fields → `ValueError` listing missing columns
- Empty fields → `ValueError` noting empty value

---

### 5. Quiz Modes (Strategy Pattern)

**Base Class:** `quiz/base.py`
```python
class QuizMode(ABC):
    @abstractmethod
    def run(self, cards: List[Flashcard]) -> QuizResult:
        """Run quiz and return results."""
        pass
```

#### Ordering-Based Modes (Specification-Compliant)

**SequentialMode** (`quiz/sequential_mode.py`)
- Presents cards in original deck order
- Asks for definition given term
- Deterministic: same order every session
- Use case: Learning in structured sequence

**RandomMode** (`quiz/random_mode.py`)
- Shuffles card order before presenting
- Asks for definition given term
- Randomized: different order each session
- Use case: Testing recall without memory order dependency

**AdaptiveMode** (`quiz/adaptive_mode.py`)
- Presents cards in order
- Re-queues cards answered incorrectly
- Incorrect cards repeat until correct
- Use case: Focusing practice on weak areas

#### Legacy Modes (Content-Based)

These modes differentiate by **question content type** rather than card ordering:

**AcronymMode** - Show definition, ask for acronym  
**DefinitionMode** - Show acronym, ask for definition  
**RandomDrill** - Randomly alternate between above

These are maintained for backward compatibility but are not part of the specification.

---

### 6. Factory Pattern (`quiz/factory.py`)

**Purpose:** Encapsulate mode instantiation and registration

```python
class QuizModeFactory:
    MODES: Dict[str, Type[QuizMode]] = {}
    
    @staticmethod
    def create(mode_name: str) -> QuizMode
    
    @staticmethod
    def register(mode_name: str, mode_class: Type[QuizMode])
    
    @staticmethod
    def available_modes() -> List[str]
```

**Benefits:**
- Open/Closed Principle: Add modes without changing main.py
- Centralized mode management
- Clear error messages for unknown modes

---

### 7. Presentation Layer (`presentation.py`)

**Purpose:** Terminal UI and output formatting

**TerminalPresenter Class:**
- `display_term(card, num, total)` - Show term, ask for definition
- `display_card(card, num, total)` - Show full card
- `get_user_input(prompt)` - Prompt and read user response
- `display_message(text, style)` - Colored output (green/red)
- `display_result(result)` - Show final statistics

**Features:**
- ANSI color codes (configured in AppConfig)
- Progress display (Card N/Total)
- Styled feedback (✓ Correct / ✗ Incorrect)

---

## Data Flow

```mermaid
flowchart TD
    A["👤 User Input<br/>(CLI Arguments)"] -->|--mode, --data-dir, --mask| B["main.py<br/>_parse_arguments()"]
    B -->|Returns| C["AppConfig<br/>(with defaults merged)"]
    C -->|Passes to| D["_get_flashcards()"]
    D -->|Calls| E["utils/file_handler.py<br/>load_flashcards()"]
    E -->|Returns| F["List[Flashcard]"]
    C -->|Mode name| G["QuizModeFactory<br/>.create()"]
    G -->|Returns instance| H["QuizMode<br/>(Sequential/Random/Adaptive)"]
    
    F -->|Pass to| I["quiz_mode.run()"]
    H -->|Instantiate| I
    
    I -->|For each card| J{"Strategy-based<br/>Card Ordering"}
    J -->|Display| K["presentation<br/>.display_question()"]
    K -->|Show| L["User Sees Question"]
    L -->|Answer| M["Get user_input()"]
    M -->|Validate| N["Check answer"]
    N -->|Feedback| O["display_feedback()"]
    O -->|Continue loop| P["Track score & missed"]
    P -->|Next card| I
    
    I -->|Complete quiz| Q["QuizResult<br/>(score, missed, duration)"]
    Q -->|Display| R["presentation<br/>.display_result()"]
    R -->|Show| S["📊 Final Statistics"]
    S -->|Exit| T["✅ Program Exit"]
    
    style A fill:#e1f5ff
    style B fill:#fff3e0
    style C fill:#f3e5f5
    style E fill:#e8f5e9
    style H fill:#fce4ec
    style I fill:#fff9c4
    style S fill:#c8e6c9
    style T fill:#a5d6a7
```

---

## Design Patterns

### Strategy Pattern (Quiz Modes)

**Problem:** Different ways to order questions for learning

**Solution:** Define an interface (`QuizMode`) and let subclasses implement different strategies

#### Class Hierarchy

```mermaid
classDiagram
    class QuizMode {
        <<abstract>>
        +run(cards: List[Flashcard]) QuizResult*
    }
    
    class SequentialMode {
        +run(cards: List[Flashcard]) QuizResult
        -display_question()
        -check_answer()
    }
    
    class RandomMode {
        +run(cards: List[Flashcard]) QuizResult
        -shuffle_cards()
        -check_answer()
    }
    
    class AdaptiveMode {
        +run(cards: List[Flashcard]) QuizResult
        -queue_missed_cards()
        -check_answer()
    }
    
    class AcronymMode {
        <<legacy>>
        +run(cards: List[Flashcard]) QuizResult
    }
    
    class DefinitionMode {
        <<legacy>>
        +run(cards: List[Flashcard]) QuizResult
    }
    
    class RandomDrill {
        <<legacy>>
        +run(cards: List[Flashcard]) QuizResult
    }
    
    QuizMode <|-- SequentialMode
    QuizMode <|-- RandomMode
    QuizMode <|-- AdaptiveMode
    QuizMode <|-- AcronymMode
    QuizMode <|-- DefinitionMode
    QuizMode <|-- RandomDrill
    
    note "✅ Spec-Compliant: Ordering-based"
        SequentialMode
        RandomMode
        AdaptiveMode
    end
    
    note "🔄 Legacy: Content-based (backward compatible)"
        AcronymMode
        DefinitionMode
        RandomDrill
    end
```

**Benefits:**
- Runtime mode selection without conditional logic
- Easy to add new ordering strategies
- Clear separation of concerns per mode
- Each mode encapsulates its ordering algorithm

### Factory Pattern (Mode Selection)

**Problem:** Decouple main.py from specific mode classes; support dynamic mode selection

**Solution:** Centralized factory for mode creation and registration

#### Factory Interaction

```mermaid
graph TD
    A["main.py"] -->|factory.create<br/>Sequential| B["QuizModeFactory"]
    B -->|lookup MODES dict| C{"Mode registered?"}
    C -->|Yes| D["Instantiate<br/>SequentialMode"]
    C -->|No| E["Raise ValueError<br/>with available modes"]
    D -->|Return instance| A
    E -->|Return error| A
    
    B -->|MODES Registry| F["sequential → SequentialMode"]
    B -->|MODES Registry| G["random → RandomMode"]
    B -->|MODES Registry| H["adaptive → AdaptiveMode"]
    B -->|MODES Registry| I["acronym → AcronymMode<br/>[legacy]"]
    B -->|MODES Registry| J["definition → DefinitionMode<br/>[legacy]"]
    B -->|MODES Registry| K["random → RandomDrill<br/>[legacy]"]
    
    style B fill:#fce4ec
    style D fill:#a5d6a7
    style E fill:#ef9a9a
    style F fill:#c8e6c9
    style G fill:#c8e6c9
    style H fill:#c8e6c9
    style I fill:#ffe0b2
    style J fill:#ffe0b2
    style K fill:#ffe0b2
```

**Benefits:**
- Add new modes without changing main.py
- Centralized mode management
- Informative error messages for unknown modes
- Supports runtime mode registration

---

## Architecture Alignment Changes (2026-12-10)

### Before: Content-Based Modes

```mermaid
classDiagram
    class QuizMode {
        <<abstract>>
        +run()
    }
    
    class AcronymMode {
        <<issue>>
        Show Definition
        Ask for Acronym
    }
    
    class DefinitionMode {
        <<issue>>
        Show Acronym
        Ask for Definition
    }
    
    class RandomDrill {
        <<issue>>
        Mix Question Types
    }
    
    QuizMode <|-- AcronymMode
    QuizMode <|-- DefinitionMode
    QuizMode <|-- RandomDrill
    
    note "❌ PROBLEM:\nModes differentiate by QUESTION CONTENT TYPE\nnot by CARD ORDERING STRATEGY"
        AcronymMode
        DefinitionMode
        RandomDrill
    end
```

### After: Ordering-Based Modes (Spec-Compliant)

```mermaid
classDiagram
    class QuizMode {
        <<abstract>>
        +run()
    }
    
    class SequentialMode {
        <<compliant>>
        Present in Original Order
        Ask for Definition
    }
    
    class RandomMode {
        <<compliant>>
        Present in Shuffled Order
        Ask for Definition
    }
    
    class AdaptiveMode {
        <<compliant>>
        Re-queue Incorrect Cards
        Ask for Definition
    }
    
    QuizMode <|-- SequentialMode
    QuizMode <|-- RandomMode
    QuizMode <|-- AdaptiveMode
    
    note "✅ SOLUTION:\nModes differentiate by CARD ORDER STRATEGY\nMatching specification requirements"
        SequentialMode
        RandomMode
        AdaptiveMode
    end
```

### Module Organization Changes

**Before:**

```mermaid
graph TD
    A["project/starter/"]
    A --> B["main.py<br/>(imports loader.py)"]
    A --> C["❌ loader.py<br/>(Wrong location!)"]
    A --> D["quiz/"]
    A --> E["utils/<br/>(empty)"]
    
    D --> F["acronym_mode.py"]
    D --> G["definition_mode.py"]
    D --> H["random_drill.py"]
    
    E --> I["__init__.py"]
    
    style C fill:#ef9a9a
    style B fill:#fff9c4
```

**After:**

```mermaid
graph TD
    A["project/starter/"]
    A --> B["main.py<br/>(imports from utils/)"]
    A --> D["quiz/"]
    A --> E["utils/"]
    
    D --> F["✅ sequential_mode.py<br/>(New)"]
    D --> G["✅ random_mode.py<br/>(New)"]
    D --> H["✅ adaptive_mode.py<br/>(New)"]
    D --> I["acronym_mode.py<br/>(legacy)"]
    D --> J["definition_mode.py<br/>(legacy)"]
    D --> K["random_drill.py<br/>(legacy)"]
    
    E --> L["__init__.py"]
    E --> M["✅ file_handler.py<br/>(Moved from root)"]
    
    style B fill:#fff9c4
    style F fill:#a5d6a7
    style G fill:#a5d6a7
    style H fill:#a5d6a7
    style M fill:#a5d6a7
    style I fill:#ffe0b2
    style J fill:#ffe0b2
    style K fill:#ffe0b2
```

### Configuration Changes

```mermaid
graph LR
    A["BEFORE<br/>Configuration"] -->|Updated| B["AFTER<br/>Configuration"]
    
    A --> A1["data_dir = './decks'"]
    A --> A2["mode = 'acronym'"]
    A --> A3["CLI: --mode acronym<br/>--mode definition<br/>--mode random"]
    
    B --> B1["data_dir = './data'"]
    B --> B2["mode = 'sequential'"]
    B --> B3["CLI: --mode sequential<br/>--mode random<br/>--mode adaptive<br/>(legacy modes work)"]
    
    style A fill:#ffcdd2
    style B fill:#c8e6c9
    style A1 fill:#ffe0b2
    style A2 fill:#ffe0b2
    style A3 fill:#ffe0b2
    style B1 fill:#a5d6a7
    style B2 fill:#a5d6a7
    style B3 fill:#a5d6a7
```

---

## Test Organization

Tests are organized by **requirement category**, not by implementation module:

### test_flashcard_loader.py
- Loading valid flashcards (array format)
- Handling invalid JSON
- Validating required fields
- File I/O error handling

### test_quiz_modes.py
- Factory mode registration
- Factory returns correct mode classes
- Adaptive mode behavior (repeating incorrect cards)
- Mode execution and scoring

### test_integration.py
- Full quiz session flows
- Multiple mode execution
- Results calculation and accuracy
- Edge cases (all correct, all incorrect)

### Additional Test Files
- `test_config.py` - Configuration loading/saving
- `test_presentation.py` - UI output formatting
- `test_factory.py` - Factory pattern behavior
- Mode-specific tests: `test_acronym_mode.py`, `test_definition_mode.py`, `test_random_drill.py`

**Coverage:** 93% (exceeds 80% target)

---

## Configuration

### CLI Arguments
```bash
python main.py \
  --mode sequential        # Quiz mode: sequential, random, adaptive
  --data-dir ./data       # Directory containing flashcard files
  --mask "*.json"         # Glob pattern for flashcard files
```

### Environment Variables
```bash
FLASHCARD_DATA_DIR=./data
FLASHCARD_FILE_MASK="*.json"
FLASHCARD_MODE=sequential
```

### Defaults
```python
data_dir = "./data"
file_mask = "*.json"
mode = "sequential"
styles = {
    "prompt": "\033[94m",      # Blue
    "correct": "\033[92m",     # Green
    "incorrect": "\033[91m",   # Red
    "reset": "\033[0m",        # Reset
    "header": "\033[1;36m",    # Bright cyan
}
```

---

## Error Handling

**User-Facing Errors:**
- Friendly messages without Python tracebacks
- Specific guidance (file paths, missing fields)
- Recovered from with helpful suggestions

**Examples:**
- Missing data directory → "Data directory not found: ./data"
- Malformed JSON → "Malformed JSON in glossary.json: Expecting value: line 1 column 2"
- Missing field → "Missing required fields: {'definition'}"
- Empty field → "'term' field cannot be empty"

**Implementation:**
- Catch specific exception types (not bare `except:`)
- Wrap errors with context
- Display via stderr with clear formatting

---

## Separation of Concerns

| Module | Responsibility |
|--------|-----------------|
| `main.py` | Orchestration, CLI argument parsing |
| `config.py` | Configuration management |
| `models.py` | Data structures and validation |
| `utils/file_handler.py` | File I/O and JSON parsing |
| `quiz/base.py` | Quiz mode interface |
| `quiz/*.py` modes | Quiz implementation strategies |
| `quiz/factory.py` | Mode instantiation |
| `presentation.py` | Terminal UI and formatting |

### Module Dependency Graph

**Before (Tangled):**

```mermaid
graph TD
    A["main.py"]
    
    A -->|❌ Direct import<br/>from root| B["loader.py<br/>(Wrong location)"]
    A -->|❌ Direct coupling| C["acronym_mode.py"]
    A -->|❌ Direct coupling| D["definition_mode.py"]
    A -->|❌ Direct coupling| E["random_drill.py"]
    
    F["❌ Issues:<br/>• Loader in wrong location<br/>• Tight coupling to modes<br/>• Hard to extend"]
    
    style A fill:#fff9c4
    style B fill:#ef9a9a
    style C fill:#ef9a9a
    style D fill:#ef9a9a
    style E fill:#ef9a9a
    style F fill:#ef9a9a
```

**After (Clean):**

```mermaid
graph TD
    A["main.py<br/>(Orchestrator)"]
    
    A -->|config| B["config.py"]
    A -->|load data| C["utils/file_handler.py"]
    A -->|create mode| D["quiz/factory.py"]
    A -->|display UI| E["presentation.py"]
    
    B --> B1["AppConfig"]
    C --> C1["load_flashcards"]
    D --> D1["QuizModeFactory"]
    E --> E1["TerminalPresenter"]
    
    D1 -->|Any registered<br/>QuizMode| F["quiz/base.py"]
    
    F --> G["SequentialMode"]
    F --> H["RandomMode"]
    F --> I["AdaptiveMode"]
    F --> J["AcronymMode"]
    F --> K["DefinitionMode"]
    F --> L["RandomDrill"]
    
    C --> M["models.py"]
    
    style A fill:#fff9c4
    style B fill:#e8f5e9
    style C fill:#e8f5e9
    style D fill:#fce4ec
    style E fill:#e1f5fe
    style F fill:#f3e5f5
    style G fill:#c8e6c9
    style H fill:#c8e6c9
    style I fill:#c8e6c9
    style J fill:#ffe0b2
    style K fill:#ffe0b2
    style L fill:#ffe0b2
    style M fill:#f3e5f5
    
    N["✅ Improvements:<br/>• File handler in correct location<br/>• Loose coupling via factory<br/>• Clear modular hierarchy<br/>• Easy to extend with new modes"]
    
    style N fill:#a5d6a7
```

---

## Specification Compliance

✅ **Loaded Requirements:**
- Load flashcards from JSON in array and object formats
- Validate JSON and show friendly error messages
- Three quiz modes (sequential, random, adaptive) based on ordering strategy
- Strategy and Factory patterns correctly implemented
- Argparse CLI with --mode, --data-dir flags
- Colored output (green/red)
- Graceful exit handling

✅ **Testing Requirements:**
- Loader tests (test_flashcard_loader.py)
- Quiz logic tests (test_quiz_modes.py)
- Integration tests (test_integration.py)
- Coverage: 93% (target: >80%)

---

## Future Enhancements

Potential improvements without breaking current architecture:

1. **Spaced Repetition:** Schedule reviews based on difficulty
2. **Statistics Tracking:** Persist session history
3. **Category Support:** Quiz by topic/category
4. **Difficulty Weighting:** Weight harder cards
5. **Markdown Support:** Parse markdown in definitions
6. **Multiple Input Formats:** CSV, YAML, database
7. **Review Mode:** Show statistics and retry missed cards
8. **Performance Analytics:** Graph progress over time

All could be added without modifying core abstractions (Strategy/Factory patterns).

---

## References

- **Design Patterns:** Gang of Four - Strategy Pattern, Factory Pattern
- **Code Style:** PEP 8 - Python Enhancement Proposal
- **Testing:** pytest framework with coverage tracking
- **Configuration:** Dataclasses with validation
- **CLI:** argparse - standard Python argument parser
