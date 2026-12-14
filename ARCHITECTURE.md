# Flashcard Quizzer: Detailed Architecture (Option 1)

## Executive Summary

**Selected Architecture:** Option 1 — Pattern-Enhanced Standard Library (Procedural + Strategy/Factory)

This document details the production-ready architecture for a lightweight CLI tool to help new hires memorize server acronyms. It follows SOLID principles explicitly, uses proven design patterns, and maintains a strict "no unnecessary dependencies" philosophy.

**Key Characteristics:**
- Zero external dependencies (stdlib only)
- Strategy pattern for extensible quiz modes
- Factory pattern for mode creation
- Config-driven styling (no decorators or framework magic)
- Explicit, readable code prioritizing clarity over convenience

---

## SOLID Principles Applied to This Architecture

### S — Single Responsibility Principle
Each module has one clear responsibility:
- **loader.py** → JSON validation and flashcard loading
- **quiz/base.py** → Quiz mode contract (ABC)
- **quiz/acronym_mode.py** → Acronym-to-definition quiz logic only
- **quiz/factory.py** → Mode instantiation only
- **presentation.py** → Terminal output and styling only
- **config.py** → Configuration defaults and structure only

**Why:** Modules can be tested, modified, and understood independently.

### O — Open/Closed Principle
The system is **open for extension** (adding new quiz modes), **closed for modification** (main.py unchanged):
- New quiz mode? Create `quiz/new_mode.py` and register in factory
- New styling? Update `styles.json`, not code
- New data source? Extend loader.py with minimal changes to core logic

**Why:** Future enhancements don't require refactoring existing code.

### L — Liskov Substitution Principle
All `QuizMode` subclasses are genuinely interchangeable:
- Each implements the same contract: `run(cards: List[Flashcard]) -> QuizResult`
- No subclass changes the meaning of "run a quiz"
- All modes behave consistently from the caller's perspective

**Why:** Factory and presentation layers don't need to know about specific mode types.

### I — Interface Segregation Principle
Clients depend only on the methods they use:
- Quiz modes depend only on `QuizMode.run()` interface
- Presentation layer depends only on `config.get()` and `Flashcard.term/definition` attributes
- No bloated interfaces; no unused methods

**Why:** Changes to one mode's internal methods don't ripple through the system.

### D — Dependency Inversion Principle
High-level modules depend on abstractions, not concrete implementations:
- `main.py` depends on `QuizMode` (abstract)
- `main.py` calls `QuizModeFactory.create()` (abstracts mode selection)
- Presentation layer receives config, doesn't hardcode styling

**Why:** Swapping implementations (e.g., new mode, new config format) doesn't require changes to orchestration logic.

---

## Option 1: Pattern-Enhanced Standard Library (Procedural + Strategy/Factory)

### Core Concept & Data Flow
```
JSON Config → Load (json) → Flashcard objects (dataclass) 
  → CLI Router (argparse) → QuizModeFactory (Strategy pattern) 
  → Quiz Engine (strategy objects) → TerminalPresenter (config-driven styling) → stdout
```

**Key Idea:** Maximize stdlib, minimize dependencies. Use Strategy and Factory patterns for extensibility and clarity. Config-driven styling replaces framework magic. No decorators—only explicit, readable function calls.

## Module Architecture: Detailed Breakdown

### Complete Project Structure

```
flashcard_quizzer/
├── main.py                      # Entry point, CLI orchestration, explicit routing
├── models.py                    # Dataclasses: Flashcard, QuizResult, QuizStats
├── loader.py                    # JSON validation, flashcard loading, error handling
├── config.py                    # AppConfig dataclass, defaults, config loading
├── presentation.py              # TerminalPresenter: display logic, styling interpreter
├── quiz/
│   ├── __init__.py             # Package initialization, exports
│   ├── base.py                 # QuizMode ABC (Strategy pattern base class)
│   ├── acronym_mode.py         # AcronymMode(QuizMode) concrete implementation
│   ├── definition_mode.py      # DefinitionMode(QuizMode) concrete implementation
│   ├── random_drill.py         # RandomDrill(QuizMode) concrete implementation
│   └── factory.py              # QuizModeFactory (Factory pattern)
├── styles.json                  # Color/styling markup, interpreted by presenter
├── config.json                  # Application config: data_dir, file_mask, styles
└── data/
    ├── servers.json            # Sample flashcard deck
    ├── networks.json           # Another sample deck
    └── *.json                   # Additional decks follow naming convention
```

### Module Responsibilities

#### **main.py** — CLI Orchestration & Entry Point
**Responsibilities:**
- Parse command-line arguments (argparse)
- Load application configuration
- Route to appropriate quiz mode via factory
- Coordinate between loader, quiz modes, and presenter
- Handle top-level errors and exit codes

**SOLID Alignment:** 
- SRP: Only responsible for orchestration, not quiz logic or styling
- DIP: Depends on abstract `QuizMode`, not concrete implementations
- OSP: No conditional chains; uses factory for extensibility

**Key Functions:**
```python
def main(args: List[str]) -> int
def _get_flashcards(config: AppConfig) -> List[Flashcard]
def _run_quiz(mode: QuizMode, cards: List[Flashcard]) -> QuizResult
```

**Max ~80 lines:** Thin orchestration layer.

---

#### **models.py** — Domain Data Structures
**Responsibilities:**
- Define data contracts: `Flashcard`, `QuizResult`, `QuizStats`
- Use dataclasses for clarity and immutability
- Include validation helpers

**SOLID Alignment:**
- SRP: Pure data modeling, no behavior
- ISP: Small, focused dataclasses; only necessary attributes

**Key Classes:**
```python
@dataclass
class Flashcard:
    term: str
    definition: str
    
    def __post_init__(self) -> None:
        # Validation: ensure both fields present and non-empty

@dataclass
class QuizResult:
    score: int
    total: int
    duration_seconds: float
    missed_cards: List[Flashcard]

@dataclass
class QuizStats:
    total_questions: int
    correct_answers: int
    incorrect_answers: int
    accuracy_percentage: float
```

**Max ~100 lines:** Pure data structures.

---

#### **config.py** — Configuration Management
**Responsibilities:**
- Define `AppConfig` dataclass with sensible defaults
- Load config from JSON file
- Manage application-wide settings (data_dir, file_mask, styling)

**SOLID Alignment:**
- SRP: Configuration loading and defaults only
- DIP: Other modules depend on `AppConfig` interface, not implementation

**Key Classes:**
```python
@dataclass
class AppConfig:
    data_dir: str = "./decks"
    file_mask: str = "*.json"
    mode: str = "acronym"
    styles: Dict[str, str] = field(default_factory=lambda: {...})
    
    @classmethod
    def from_file(cls, path: str) -> 'AppConfig':
        # Load from JSON, merge with defaults

    @classmethod
    def from_env(cls) -> 'AppConfig':
        # Support FLASHCARD_DATA_DIR env var
```

**Max ~80 lines:** Lightweight config object.

---

#### **loader.py** — JSON Validation & Flashcard Loading
**Responsibilities:**
- Read JSON files from data directory
- Validate JSON schema (required fields)
- Convert JSON to `Flashcard` objects
- Provide informative error messages

**SOLID Alignment:**
- SRP: JSON loading and validation only
- OSP: Can be extended to support CSV/YAML without changing quiz logic

**Key Functions:**
```python
def load_flashcards(config: AppConfig) -> List[Flashcard]:
    """Load all flashcards matching file_mask from data_dir."""

def _load_json_file(file_path: str) -> List[dict]:
    """Load single JSON file, validate structure."""

def _validate_flashcard_dict(data: dict, file_path: str, index: int) -> Flashcard:
    """Validate dict has required fields, return Flashcard."""
    
    # Raises ValueError with helpful context
```

**Error Handling:**
- `FileNotFoundError` → data_dir doesn't exist
- `JSONDecodeError` → malformed JSON
- `ValueError` → missing required fields (term, definition)
- `ValueError` → empty deck

**Max ~120 lines:** Focused validation logic.

---

#### **quiz/base.py** — Quiz Mode Abstract Base Class (Strategy Pattern)
**Responsibilities:**
- Define the `QuizMode` interface (ABC)
- Establish contract all modes must implement
- Document expected behavior

**SOLID Alignment:**
- DIP: Abstract base; implementations depend on this interface
- ISP: Minimal interface: only `run()` method required

**Key Class:**
```python
from abc import ABC, abstractmethod
from typing import List

class QuizMode(ABC):
    """Abstract base class for quiz modes.
    
    All quiz modes implement the same interface:
    accept a list of flashcards, run the quiz, return results.
    """
    
    @abstractmethod
    def run(self, cards: List[Flashcard]) -> QuizResult:
        """Run the quiz with given flashcards.
        
        Args:
            cards: Non-empty list of Flashcard objects
            
        Returns:
            QuizResult with score, duration, missed cards
            
        Raises:
            ValueError: If cards list is empty
        """
```

**Max ~20 lines:** Pure abstraction, no implementation.

---

#### **quiz/acronym_mode.py** — Acronym-to-Definition Mode
**Responsibilities:**
- Implement the acronym→definition quiz mode
- Display definition, prompt for acronym
- Track correct/incorrect answers
- Return results

**SOLID Alignment:**
- SRP: Only handles acronym-to-definition logic
- LSP: Satisfies `QuizMode` contract; interchangeable with other modes

**Key Class:**
```python
class AcronymMode(QuizMode):
    def run(self, cards: List[Flashcard]) -> QuizResult:
        # 1. Shuffle cards (optional)
        # 2. For each card:
        #    - Display definition
        #    - Get user input (acronym)
        #    - Check if correct
        # 3. Return QuizResult(score, total, duration, missed)
```

**Max ~80 lines:** Clean, focused quiz mode.

---

#### **quiz/definition_mode.py** — Definition-to-Acronym Mode
**Responsibilities:**
- Implement the definition→acronym quiz mode (reverse)
- Display acronym, prompt for definition
- Track results

**SOLID Alignment:** Same as AcronymMode — interchangeable implementations.

---

#### **quiz/random_drill.py** — Random Mix Mode
**Responsibilities:**
- Implement mixed quiz mode (randomly alternate between acronym→def and def→acronym)
- Internal use of AcronymMode and DefinitionMode

**SOLID Alignment:** Composition of existing modes; no violation of SOLID.

---

#### **quiz/factory.py** — Quiz Mode Factory (Factory Pattern)
**Responsibilities:**
- Encapsulate mode selection logic
- Map mode names to implementations
- Provide informative error messages for invalid modes

**SOLID Alignment:**
- SRP: Mode selection only
- OSP: To add a mode: register in `MODES` dict, no changes to main.py
- DIP: Returns abstract `QuizMode`, not concrete types

**Key Class:**
```python
class QuizModeFactory:
    MODES = {
        'acronym': AcronymMode,
        'definition': DefinitionMode,
        'random': RandomDrill,
    }
    
    @staticmethod
    def create(mode_name: str) -> QuizMode:
        """Create a quiz mode by name.
        
        Args:
            mode_name: Mode name (key in MODES dict)
            
        Returns:
            QuizMode instance
            
        Raises:
            ValueError: If mode_name not found with available modes listed
        """
```

**Max ~40 lines:** Simple registry + error handling.

---

#### **presentation.py** — Terminal Output & Styling
**Responsibilities:**
- Display flashcards and results
- Handle user input from terminal
- Interpret config-driven styling (ANSI codes)
- Format output for readability

**SOLID Alignment:**
- SRP: Terminal UI only; no quiz logic
- OSP: To change styling, update `styles.json`, not code

**Key Class:**
```python
class TerminalPresenter:
    def __init__(self, config: AppConfig):
        self.config = config
    
    def display_card(self, card: Flashcard) -> None:
        # Display definition with styled colors
    
    def get_user_input(self, prompt: str) -> str:
        # Read from terminal, handle EOF
    
    def display_result(self, result: QuizResult) -> None:
        # Show score, missed cards, final message
    
    def _apply_style(self, text: str, style_key: str) -> str:
        # Apply ANSI codes from config["styles"][style_key]
```

**Max ~100 lines:** Clean presentation logic.

---

## Architecture Diagrams

### Class Diagram (Mermaid)

```mermaid
classDiagram
    class AppConfig {
        -str data_dir
        -str file_mask
        -str mode
        -Dict[str,str] styles
        +from_file(path)* AppConfig
        +from_env()* AppConfig
    }
    
    class Flashcard {
        -str term
        -str definition
        +__post_init__()*
    }
    
    class QuizResult {
        -int score
        -int total
        -float duration_seconds
        -List~Flashcard~ missed_cards
    }
    
    class QuizMode {
        <<abstract>>
        +run(cards)*List~QuizResult~
    }
    
    class AcronymMode {
        +run(cards)*List~QuizResult~
        -_shuffle_cards()
        -_check_answer()
    }
    
    class DefinitionMode {
        +run(cards)*List~QuizResult~
    }
    
    class RandomDrill {
        +run(cards)*List~QuizResult~
        -_choose_random_mode()
    }
    
    class QuizModeFactory {
        -Dict MODES
        +create(mode_name)*QuizMode
    }
    
    class TerminalPresenter {
        -AppConfig config
        +display_card(card)
        +get_user_input(prompt)* str
        +display_result(result)
        -_apply_style(text, style_key)* str
    }
    
    QuizMode <|-- AcronymMode
    QuizMode <|-- DefinitionMode
    QuizMode <|-- RandomDrill
    QuizModeFactory --> QuizMode
    TerminalPresenter --> AppConfig
    QuizMode --> Flashcard
    QuizMode --> QuizResult
    AcronymMode --> Flashcard
    DefinitionMode --> Flashcard
```

### Module Dependency Diagram (Mermaid)

```mermaid
graph TD
    subgraph Core["Core Application"]
        main["main.py<br/>(Orchestration)"]
        config["config.py<br/>(Configuration)"]
        loader["loader.py<br/>(Data Loading)"]
        models["models.py<br/>(Domain Models)"]
        presentation["presentation.py<br/>(Terminal UI)"]
    end

    subgraph Quiz["Quiz Strategy Engine"]
        factory["quiz/factory.py<br/>(Mode Selection)"]
        base["quiz/base.py<br/>(Strategy Interface)"]
        acronym["quiz/acronym_mode.py<br/>(Concrete Mode)"]
        definition["quiz/definition_mode.py<br/>(Concrete Mode)"]
        random_drill["quiz/random_drill.py<br/>(Concrete Mode)"]
    end

    subgraph Assets["Data & Styling"]
        styles["styles.json<br/>(UI Styling)"]
        data["data/<br/>(Flashcard Files)"]
    end

    main -->|loads| config
    main -->|loads| loader
    main -->|uses| factory
    main -->|uses| presentation
    loader -->|validates| models
    loader -->|reads| data
    factory -->|creates| base
    acronym -.->|implements| base
    definition -.->|implements| base
    random_drill -.->|implements| base
    presentation -->|loads| styles
    presentation -->|reads| config
    presentation -->|displays| models

    style main fill:#e1f5ff
    style config fill:#f3e5f5
    style loader fill:#e8f5e9
    style models fill:#fff3e0
    style presentation fill:#fce4ec
    style factory fill:#f1f8e9
    style base fill:#e0f2f1
    style acronym fill:#e0f2f1
    style definition fill:#e0f2f1
    style random_drill fill:#e0f2f1
    style styles fill:#ede7f6
    style data fill:#fbe9e7
```

### Data Flow Through Modules

```
1. START
   ↓
2. main.py: Parse CLI args → Load AppConfig
   ↓
3. config.py: Merge defaults + file + env vars
   ↓
4. loader.py: Read data_dir/*.json → Validate JSON → Create Flashcards
   ↓
5. quiz/factory.py: mode_name → Instantiate QuizMode (Strategy)
   ↓
6. QuizMode.run(cards):
   - Display via presentation.py (uses TerminalPresenter + styles.json)
   - Get user input via presentation.py
   - Score answers
   - Return QuizResult
   ↓
7. main.py: Display results via presentation.py
   ↓
8. Exit
```

---

## Extension Mechanism
Add a new quiz mode:
1. Create `flashcard_quizzer/quiz/new_mode.py` with `class NewMode(QuizMode): def run(self, cards) -> QuizResult:`
2. Register in `quiz/factory.py`: `MODES = {'new_mode': NewMode}`
3. Mode is immediately available via CLI: `flashcard_quizzer --mode new_mode`

**Friction:** Very low. Factory auto-discovers modes; no changes to main.py or argparse needed.

---

## Configuration System

### Configuration File Format (config.json)

```json
{
  "data_dir": "./decks",
  "file_mask": "*.json",
  "mode": "acronym",
  "styles": {
    "prompt": "\u001b[94m",
    "correct": "\u001b[92m",
    "incorrect": "\u001b[91m",
    "reset": "\u001b[0m",
    "header": "\u001b[1;36m"
  }
}
```

**Configuration Options:**
- **data_dir** (string): Directory containing flashcard JSON files. Default: `./decks`
- **file_mask** (string): Glob pattern for flashcard files. Default: `*.json`
- **mode** (string): Default quiz mode. Default: `acronym`
- **styles** (object): ANSI color codes for terminal output. Each style key maps to an ANSI escape sequence.

### How Input Files Are Loaded

**File Discovery & Mask Pattern:**
1. User specifies `data_dir` (config or CLI arg, default `./decks`)
2. System applies `file_mask` pattern (default `*.json`)
3. Example: `loader.py` loads all files in `./decks/` matching `*.json`

**Expected JSON Format (per flashcard file):**
```json
[
  {
    "term": "API",
    "definition": "Application Programming Interface"
  },
  {
    "term": "DNS",
    "definition": "Domain Name System"
  }
]
```

**Validation:**
- File must be valid JSON
- Each item must have `term` and `definition` fields (non-empty strings)
- Errors include file path and line info for debugging

### How New Quiz Modes Are Added

**Step 1: Create the Mode File**
Create `flashcard_quizzer/quiz/my_mode.py`:
```python
from quiz.base import QuizMode
from models import Flashcard, QuizResult
from typing import List

class MyMode(QuizMode):
    def run(self, cards: List[Flashcard]) -> QuizResult:
        # Your custom quiz logic here
        pass
```

**Step 2: Register in Factory**
Edit `flashcard_quizzer/quiz/factory.py`:
```python
from quiz.my_mode import MyMode

class QuizModeFactory:
    MODES = {
        'acronym': AcronymMode,
        'definition': DefinitionMode,
        'random': RandomDrill,
        'my_mode': MyMode,  # Add this line
    }
```

**Step 3: Use via CLI**
```bash
flashcard_quizzer --mode my_mode
```

### Configuration Priority (Defaults → File → Environment Variables → CLI)

```
1. Hardcoded defaults in config.py
2. config.json file (if exists)
3. Environment variables (e.g., FLASHCARD_DATA_DIR)
4. Command-line arguments (highest priority)
```

**Example:**
```bash
export FLASHCARD_DATA_DIR=/custom/path
flashcard_quizzer --mode random  # Uses /custom/path, random mode
```

### Directory Structure Conventions

```
project_root/
├── flashcard_quizzer/
│   ├── __main__.py              # python -m flashcard_quizzer
│   ├── main.py
│   ├── models.py
│   ├── loader.py
│   ├── config.py
│   ├── presentation.py
│   ├── quiz/
│   │   ├── __init__.py
│   │   ├── base.py
│   │   ├── acronym_mode.py
│   │   ├── definition_mode.py
│   │   ├── random_drill.py
│   │   └── factory.py
│   ├── styles.json              # Default ANSI colors
│   └── config.json              # Default config (optional)
├── decks/                        # Data directory (default)
│   ├── servers.json
│   ├── networks.json
│   └── security.json
├── tests/
│   ├── test_loader.py
│   ├── test_models.py
│   ├── test_quiz_modes.py
│   └── test_factory.py
└── requirements.txt             # Empty for stdlib-only project
```

**Naming Convention for Data Files:**
- Flashcard files follow `*.json` pattern
- File name is arbitrary (not used in CLI)
- File content must match expected JSON schema

---

## Design Patterns Used

### 1. Strategy Pattern (Quiz Modes)
**Purpose:** Allow different quiz algorithms to be selected at runtime.

**How Applied:**
- Abstract base class `QuizMode` defines the interface: `run(cards) → QuizResult`
- Concrete implementations: `AcronymMode`, `DefinitionMode`, `RandomDrill`
- Each mode is a strategy; `main.py` doesn't know or care which one runs

**Benefits:**
- Adding a new mode doesn't require changes to main.py
- Easy to test: mock different modes independently
- Clear contract: all modes implement `run()` the same way

**Reference:** `/voc/work/project/starter/docs/design_patterns.md` → Section 1

### 2. Factory Pattern (Mode Selection)
**Purpose:** Encapsulate object creation logic and reduce conditional chains.

**How Applied:**
- `QuizModeFactory.create(mode_name)` maps string names to mode classes
- Registry dict: `MODES = {'acronym': AcronymMode, 'definition': DefinitionMode, ...}`
- Factory returns abstract `QuizMode`, not concrete type

**Benefits:**
- No `if/elif` chains in main.py
- Adding a mode: register in factory, done
- Error handling centralized: factory throws informative errors

**Reference:** `/voc/work/project/starter/docs/design_patterns.md` → Section 2

**How This Satisfies Open/Closed Principle:**
- **Open for Extension:** New mode? Add to MODES dict
- **Closed for Modification:** main.py never changes

### Optional Dependencies
- **argparse, json, dataclasses:** stdlib only (zero optional dependencies)
- **Why no click?** Decorators hide code flow. Explicit argparse routing in main.py is clearer and more testable.
- **Why config-driven styling?** Colors, formatting markup stored in JSON; `TerminalPresenter` interprets them. Separates UI styling from code logic without framework overhead.

### Pros
- ✅ **Minimal overhead.** Zero external dependencies; stdlib-only deployment.
- ✅ **Crystal-clear extensibility.** Strategy + Factory patterns make "how to add a mode" self-evident.
- ✅ **Explicit code flow.** No decorator magic; routing is straightforward and debuggable.
- ✅ **Easy testing.** Mock `QuizMode` subclasses, inject config; pure functions in presenter.
- ✅ **Fast onboarding.** New dev reads `quiz/base.py`, sees the contract, adds a mode.
- ✅ **Config-driven UI.** Colors and styling live in JSON; no need for framework features.
- ✅ **Separation of concerns.** `quiz/`, `loader.py`, `presentation.py` are clearly distinct.

### Cons
- ❌ **More files than minimal procedural.** ~9-11 modules vs. 5-6 for a pure procedural approach.
- ❌ **More classes.** Pattern scaffolding is a small upfront cost, but justified by clarity and extensibility.

### Over-Engineering Risk
**Very low.** Strategy and Factory patterns are justified—they eliminate naming discipline fragility and conditional chains. Patterns are proven, standard, and directly address extensibility needs. No unnecessary abstraction layers.

### JSON Config Example
```json
{
  "data_dir": "./decks",
  "file_mask": "*.json",
  "styles": {
    "prompt": "\u001b[94m",
    "correct": "\u001b[92m",
    "incorrect": "\u001b[91m",
    "reset": "\u001b[0m"
  }
}
```

**TerminalPresenter** interprets ANSI codes and applies them to output. No click, no color library—just explicit styling logic.

---

## Option 2: Domain-Driven with Click (Class-Based + Click CLI)

### Core Concept & Data Flow
```
JSON File → LoaderService → Flashcard domain objects 
  → QuizEngine (strategy pattern: Base → Mode subclasses) 
  → Click CLI (decorator-based routing) → TerminalPresenter → stdout
```

**Key Idea:** Click for modern CLI UX and routing. Dataclasses for domain models. Quiz modes are strategy-pattern subclasses of a base `QuizMode` class.

### Proposed Module Layout
```
flashcard_quizzer/
├── main.py                # Click app, command definitions
├── domain/
│   ├── flashcard.py      # Flashcard dataclass, constants
│   └── result.py         # QuizResult dataclass
├── loader.py             # LoaderService: JSON → Flashcards
├── quiz/
│   ├── engine.py         # QuizEngine orchestrator
│   ├── base.py           # QuizMode ABC (Strategy)
│   ├── acronym_mode.py   # AcronymMode(QuizMode)
│   ├── definition_mode.py # DefinitionMode(QuizMode)
│   └── random_drill.py   # RandomDrill(QuizMode)
├── presentation.py       # TerminalPresenter: display logic
└── config.py            # AppConfig dataclass, defaults
```

### Extension Mechanism
Add a new quiz mode:
1. Create `flashcard_quizzer/quiz/new_mode.py`
2. Define `class NewMode(QuizMode): def run(self, cards: List[Flashcard]) -> Result:`
3. Import in `flashcard_quizzer/quiz/__init__.py`
4. Register in `main.py`: `@app.command() def new_mode(config: AppConfig): engine.run(NewMode(), cards)`

**Friction:** Moderate. Must follow base class contract (run method signature), import plumbing, and click decorator pattern.

### Optional Dependencies
- **click:** Justified. Provides subcommand routing, automatic help text, type validation, and cleaner CLI UX than argparse.
- **pydantic:** Optional. Use dataclasses + manual validation initially; upgrade to pydantic if config complexity grows (env vars, schema validation, etc.).

### Pros
- ✅ **Strategy pattern scales.** Each quiz mode is a class; adding new modes is a new file + base class impl.
- ✅ **Click UX.** Automatic help, type coercion, colorized output potential, cleaner subcommands.
- ✅ **Testable quiz modes.** Mock TerminalPresenter, inject into QuizMode; no globals.
- ✅ **Config object passed down.** Cleaner than argv tuple passing; easier to extend settings.
- ✅ **Separation of concerns.** `domain/`, `quiz/`, `loader.py` are clearly distinct.

### Cons
- ❌ **More files.** ~8-10 modules vs. 5-6 in Option 1.
- ❌ **Click dependency.** One extra package; learning curve for decorators.
- ❌ **Boilerplate.** Each quiz mode needs `class X(QuizMode):` and `def run()` signature.
- ❌ **Harder to debug.** Decorator magic + strategy pattern + click routing can be harder to trace for beginners.

### Over-Engineering Risk
**Moderate.** Strategy pattern is justified for quiz modes, but if only 1-2 modes are ever used, it's premature abstraction. Watch for: unused base class ceremony, over-parameterized QuizMode init.

---

## Option 3: Configuration + Strategy Pattern with Pydantic (Config-First)

### Core Concept & Data Flow
```
Config File / Env / CLI → Pydantic validation → AppConfig 
  → PluginRegistry (loads quiz modes dynamically) 
  → QuizEngine (strategy pattern) → TerminalPresenter → stdout
```

**Key Idea:** Pydantic validates all inputs (config, flashcards). Quiz modes are registered in a plugin-like registry. Configuration-first: defaults, env overrides, CLI flags, config file all work.

### Proposed Module Layout
```
flashcard_quizzer/
├── main.py                # Entry point, pydantic config loading
├── config.py              # AppConfig (pydantic), defaults, env support
├── domain/
│   ├── flashcard.py      # Flashcard (pydantic), JSON schema validation
│   └── result.py         # QuizResult (pydantic)
├── loader.py             # LoaderService with Pydantic validation
├── quiz/
│   ├── registry.py       # QuizModeRegistry: discover & load modes
│   ├── base.py           # QuizMode ABC
│   ├── acronym_mode.py   # AcronymMode(QuizMode)
│   ├── definition_mode.py # DefinitionMode(QuizMode)
│   └── random_drill.py   # RandomDrill(QuizMode)
├── presentation.py       # TerminalPresenter
└── cli.py                # Click or argparse CLI adapter
```

### Extension Mechanism
Add a new quiz mode:
1. Create `flashcard_quizzer/quiz/new_mode.py` with `class NewMode(QuizMode):`
2. Add to registry in `quiz/registry.py`: `MODES = {'new_mode': NewMode}`
3. Mode is auto-available via CLI (no changes to main.py)

**Friction:** Low. Registry auto-discovers modes; minimal wiring needed.

### Optional Dependencies
- **pydantic:** Justified. Validates flashcard JSON schema, AppConfig, env vars, CLI args in one place. Reduces manual validation.
- **click:** Justified. Modern CLI routing; pairs well with pydantic Config.
- **Why both?** Pydantic handles data validation; click handles CLI UX. Clear separation.

### Pros
- ✅ **Config-first design.** Env vars, CLI flags, config file all supported out-of-box.
- ✅ **Registry pattern enables true plugins.** Drop a new mode file, register, done—zero changes to main.py.
- ✅ **Pydantic validation is powerful.** JSON schema errors are descriptive; env parsing is automatic.
- ✅ **Testable & flexible.** Mock registry, inject config, test quiz modes in isolation.
- ✅ **Professional-grade.** Scales to future features: logging config, API integrations, etc.

### Cons
- ❌ **Most complex.** 3 dependencies (click, pydantic, plus stdlib). Steeper learning curve.
- ❌ **Over-engineered for MVP.** Plugin registry is overkill if only 2-3 quiz modes exist.
- ❌ **More configuration.** Config object has more fields; more to test and document.
- ❌ **Pydantic + argparse/click interaction.** If using argparse for CLI, pydantic Config parsing gets awkward.

### Over-Engineering Risk
**High.** Plugin registry, pydantic Config, and sophisticated config loading are powerful but unnecessary for a small internal tool. Risk: team maintains code they don't fully understand.

---

## Comparison Matrix

| Criterion | Option 1: Patterns+Stdlib | Option 2: Click+Classes | Option 3: Pydantic+Registry |
|-----------|--------------------------|------------------------|------------------------------|
| **Simplicity** | ⭐⭐⭐⭐⭐ | ⭐⭐⭐⭐ | ⭐⭐⭐ |
| **Testability (pytest/mypy)** | ⭐⭐⭐⭐⭐ | ⭐⭐⭐⭐⭐ | ⭐⭐⭐⭐⭐ |
| **Extensibility (new modes)** | ⭐⭐⭐⭐⭐ | ⭐⭐⭐⭐ | ⭐⭐⭐⭐⭐ |
| **Code Clarity & Readability** | ⭐⭐⭐⭐⭐ | ⭐⭐⭐⭐ | ⭐⭐⭐ |
| **Onboarding for New Dev** | ⭐⭐⭐⭐⭐ | ⭐⭐⭐⭐ | ⭐⭐⭐ |
| **Terminal UX** | ⭐⭐⭐⭐ | ⭐⭐⭐⭐⭐ | ⭐⭐⭐⭐⭐ |
| **External Dependencies** | 0 | 1 (click) | 2 (click, pydantic) |
| **Lines of Code (Core)** | ~350–450 | ~400–600 | ~500–700 |
| **Configuration Flexibility** | Moderate | Moderate | High |
| **Explicit Code Flow** | ⭐⭐⭐⭐⭐ | ⭐⭐⭐ | ⭐⭐⭐ |

---

## Recommended Design: Option 1 (Pattern-Enhanced Standard Library)

### Why Option 1?

1. **Zero external dependencies.** Deploy with `python -m flashcard_quizzer`. No dependency management, no version conflicts.
2. **Explicit, readable code.** No decorators hiding intent. Argparse routing is straightforward; pattern usage is clear and debuggable.
3. **Strategy + Factory patterns provide proven extensibility.** Not over-engineered—patterns directly address the need to add quiz modes without naming discipline or conditional chains.
4. **Config-driven styling eliminates framework magic.** ANSI colors and formatting in JSON config, interpreted in `presentation.py`. No need for click's color library.
5. **Excellent for team values.** Prioritizes clarity over framework convenience. New dev reads `quiz/base.py`, understands the contract immediately, adds a mode in 20 minutes.
6. **Sweet spot for MVP + growth.** Scales to 10+ modes. Config structure supports future data sources (CSV, API) without code refactoring.

### Why Not Option 2?
- Decorator-based CLI routing obscures code flow. Click's `@app.command()` requires understanding framework magic.
- Click dependency adds 1 external package when stdlib `argparse` is sufficient.
- Terminal UX features (help text, type coercion) can be built incrementally without framework; they're not critical for MVP.
- Better suited to teams that value framework convenience over explicit code.

### Why Not Option 3?
- Pydantic + registry pattern is over-engineered for a 2-week internal tool.
- Risk: team maintains plugin infrastructure they never use.
- Configuration validation is not complex enough to justify pydantic upfront.
- Revisit in 6 months if requirements demand sophisticated env-based config or true plugin system.

---

## Phased Roadmap: Option 1 Implementation

### Phase 1: Core MVP (Week 1)
**Goal:** Minimal working CLI with 2 quiz modes using Strategy + Factory patterns.

**Modules:**
- `models.py` (Flashcard dataclass, QuizResult dataclass)
- `loader.py` (JSON → Flashcards, validation)
- `quiz/base.py` (QuizMode ABC with abstract `run()` method)
- `quiz/acronym_mode.py` (AcronymMode(QuizMode): prompt with definition, receive acronym)
- `quiz/factory.py` (QuizModeFactory.create(mode_name) → QuizMode instance)
- `presentation.py` (display_card, get_input, show_result; interprets config-driven styling)
- `config.py` (AppConfig dataclass, defaults, styling markup)
- `main.py` (argparse routing: explicit if/elif for mode selection)

**Edge Cases to Handle:**
- Empty JSON file → ValueError with helpful message
- Malformed JSON → json.JSONDecodeError caught, re-raised as ValueError
- Missing required fields (term, definition) → ValueError with field name and position
- EOF on input (non-interactive/piped input) → Handle gracefully, end quiz
- Empty flashcard deck → Warn user, exit cleanly
- Invalid mode name → ValueError with available modes listed

**Testing:** 100% coverage on loader.py, quiz/base.py, quiz/factory.py. Mock QuizMode subclasses in main.py tests.

### Phase 2: Extended Quiz Modes (Week 2)
**Goal:** Add `definition_mode`, `random_drill`.

**Modules:**
- `quiz/definition_mode.py` (DefinitionMode(QuizMode): reverse mode)
- `quiz/random_drill.py` (RandomDrill(QuizMode): mixed modes)
- Register in `quiz/factory.py`: `MODES = {'acronym': AcronymMode, 'definition': DefinitionMode, 'random': RandomDrill}`

**No changes to main.py.** Factory auto-discovers modes.

### Phase 3: Configuration & File Loading (Week 3)
**Goal:** Config file support, sensible defaults, file mask patterns.

**Modules:**
- Update `config.py` (AppConfig supports file paths, env var overrides)
- Update `loader.py` (glob pattern matching for `--mask "*.json"`)
- Update `main.py` with argparse options: `--config`, `--data-dir`, `--mask`

**Example:**
```bash
flashcard_quizzer --data-dir ./decks --mask "*.json" --mode acronym
```

### Phase 4: Results Tracking & Spaced Review (Week 4+)
**Goal:** Track quiz results, implement SRS (Spaced Repetition System).

**Modules:**
- `result_store.py` (persist results to JSON)
- `quiz/spaced_review.py` (SpacedReviewMode(QuizMode) using result history)
- Register in factory: `MODES[...]['spaced'] = SpacedReviewMode`

---

## Initial Failure & Edge-Case Risks

| Scenario | Root Cause | Mitigation |
|----------|-----------|-----------|
| **Malformed JSON file** | User hands invalid JSON | Catch `json.JSONDecodeError`, re-raise as `ValueError` with line info. Test with `pytest.raises(ValueError)`. |
| **Missing required field** | JSON has `term` but no `definition` | Dataclass validation in `Flashcard.__post_init__()` or `loader.py` check. Raise `ValueError("Flashcard missing 'definition' field")`. |
| **Empty flashcard deck** | User passes empty JSON array `[]` | Quiz mode detects empty list, raise `ValueError("No flashcards to quiz")`. Prevent quiz start. |
| **Non-interactive input (EOF)** | Running `echo "" \| flashcard_quizzer` | Catch `EOFError` from `input()`, gracefully end quiz, print final score, exit 0. |
| **File not found** | User provides invalid `--data-dir` | Catch `FileNotFoundError`, re-raise with helpful message: `"Data directory './decks' not found. Check path and try again."` |
| **Duplicate quiz modes** | Accidental mode name collision | Test registry (future), or simply test import order. Use unique, descriptive names (e.g., `AcronymMode`, not `Mode`). |

---

## Code Quality Standards (All Options)

### Module Docstrings
Every module starts with:
```python
"""
Module description: what it does, what it exports.

Example:
    >>> from flashcard_quizzer.quiz.acronym_mode import AcronymMode
    >>> mode = AcronymMode()
    >>> result = mode.run(cards)
"""
```

### Class Docstrings
```python
class Flashcard:
    """Represents a single flashcard.
    
    Attributes:
        term: The acronym or primary concept.
        definition: Full definition or description.
    """
```

### Method Docstrings
```python
def run(self, cards: List[Flashcard]) -> QuizResult:
    """Run the quiz mode.
    
    Args:
        cards: List of flashcards to quiz on.
    
    Returns:
        QuizResult with score, duration, and missed cards.
    
    Raises:
        ValueError: If cards list is empty.
    """
```

### Type Hints
Every function and method signature includes full type hints:
```python
def load_flashcards(file_path: str) -> List[Flashcard]:
    """Load flashcards from JSON file."""
```

### Constants
```python
class Flashcard:
    REQUIRED_FIELDS: ClassVar[Set[str]] = {'term', 'definition'}
```

### Validation Helper Methods
```python
def _validate_flashcard_dict(data: dict) -> None:
    """Validate JSON dict contains required fields.
    
    Raises:
        ValueError: If missing required fields.
    """
    missing = Flashcard.REQUIRED_FIELDS - set(data.keys())
    if missing:
        raise ValueError(f"Flashcard missing fields: {missing}")
```

---

## Recommended Tech Stack

| Tool | Purpose | Decision |
|------|---------|----------|
| `click` | CLI routing & help | Use (Option 2) |
| `pytest` | Unit testing | Use (all options) |
| `pytest-cov` | Coverage tracking | Use; aim for >80% |
| `mypy` | Type checking | Use; `--strict` mode |
| `black` | Code formatting | Use; run on save |
| `flake8` | Linting | Use; config in `.flake8` |
| `isort` | Import sorting | Use; run before commit |
| `pre-commit` | Git hooks | Use; enforce black, mypy, flake8 |
| `bandit` | Security scanning | Use; `bandit -r .` on CI |
| `safety` | Dependency audits | Use; check for CVEs |
| `pydantic` | Data validation | Skip for MVP; revisit Phase 3+ |

---

## Next Steps

1. **Confirm Option 2** as the starting design.
2. **Set up project structure** per Phase 1 layout.
3. **Implement Phase 1 MVP** (loader, base.py, 2 modes, main.py).
4. **Write comprehensive tests** (loader, quiz modes, presentation).
5. **Run mypy --strict** and fix all type errors.
6. **Configure pre-commit hooks** (black, flake8, isort, mypy).
7. **Document in CLAUDE.md** (architecture decisions, extension process).

---

## References

- Python 3.15 Dataclasses: https://docs.python.org/3/library/dataclasses.html
- Click Documentation: https://click.palletsprojects.com/
- Pytest Best Practices: https://docs.pytest.org/
- Type Hints (PEP 484): https://www.python.org/dev/peps/pep-0484/
- Strategy Pattern: https://en.wikipedia.org/wiki/Strategy_pattern
