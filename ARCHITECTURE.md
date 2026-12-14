# Flashcard Quizzer: Architecture

**Last updated:** 2026-12-14
**Status:** Implemented (code lives in `project/starter/`)

This is the single architecture document for the project. It covers the final design, the options considered, the decisions taken to reach it, and how the design evolved while it was built.

## Contents

1. [Overview](#1-overview)
2. [Design Options and Decision](#2-design-options-and-decision)
3. [Final Architecture](#3-final-architecture)
4. [Component Reference](#4-component-reference)
5. [Design Patterns and SOLID](#5-design-patterns-and-solid)
6. [Configuration and Data Loading](#6-configuration-and-data-loading)
7. [Error Handling and Edge Cases](#7-error-handling-and-edge-cases)
8. [Extending the Application](#8-extending-the-application)
9. [Testing and Quality](#9-testing-and-quality)
10. [Decision Log and Design Evolution](#10-decision-log-and-design-evolution)
11. [Future Enhancements](#11-future-enhancements)

---

## 1. Overview

Flashcard Quizzer is a command-line tool for memorising terms (originally server and networking acronyms for new hires). It loads decks of `term` / `definition` cards from JSON files and quizzes the user in one of three modes that differ in **how cards are ordered**:

| Mode | Behaviour |
|------|-----------|
| `sequential` | Cards in original deck order |
| `random` | Cards shuffled each session |
| `adaptive` | Cards answered wrongly are re-queued until answered correctly |

**Design goals**

- Zero runtime dependencies (standard library only).
- New quiz modes can be added without touching `main.py`.
- Explicit, readable control flow; no decorator or framework magic.
- Friendly errors for bad input, never a raw traceback.
- Fully type-hinted and testable in isolation.

---

## 2. Design Options and Decision

Three architectures were evaluated before implementation.

### Option 1: Pattern-enhanced standard library (selected)

`argparse` + dataclasses + Strategy (quiz modes) + Factory (mode creation) + config-driven ANSI styling. No third-party packages.

- Pros: no dependencies; code flow is explicit; adding a mode is one file plus one registration; easy to mock and test; quick to onboard onto.
- Cons: more files than a purely procedural script (about 9 to 11 modules); some pattern scaffolding.
- Over-engineering risk: very low. The patterns directly solve the "add modes without conditional chains" requirement.

### Option 2: Domain-driven with Click

Click for CLI routing, a `domain/` package, a `QuizEngine` orchestrator, Strategy-pattern modes.

- Pros: better built-in help, type coercion and sub-commands.
- Cons: one extra dependency; decorator-based routing hides control flow; more boilerplate (engine and domain layers).
- Over-engineering risk: moderate. The engine layer duplicates what `main.py` already does.

### Option 3: Config-first with Pydantic and a plugin registry

Pydantic validates config and cards; a registry auto-discovers quiz modes; Click or argparse as the CLI.

- Pros: powerful validation; true plugin loading; rich configuration.
- Cons: two dependencies; heaviest design; Pydantic and argparse interact awkwardly.
- Over-engineering risk: high for a small internal tool with 3 modes.

### Comparison

| Criterion | Option 1: Patterns + stdlib | Option 2: Click + classes | Option 3: Pydantic + registry |
|-----------|:---:|:---:|:---:|
| Simplicity | 5 | 4 | 3 |
| Testability | 5 | 5 | 5 |
| Extensibility (new modes) | 5 | 4 | 5 |
| Readability / explicit flow | 5 | 3 | 3 |
| Onboarding | 5 | 4 | 3 |
| Terminal UX | 4 | 5 | 5 |
| External dependencies | 0 | 1 | 2 |
| Core lines of code | ~350-450 | ~400-600 | ~500-700 |
| Configuration flexibility | Moderate | Moderate | High |

Scores are out of 5.

### Decision

**Option 1 was chosen.**

1. No dependency management or version conflicts; it runs anywhere Python runs.
2. Explicit `argparse` routing is easier to debug and teach than Click decorators.
3. Strategy + Factory deliver the extensibility Options 2 and 3 offer, at a fraction of the weight.
4. Config-driven ANSI styling replaces any need for a colour or UI library.
5. Click's UX benefits (richer help, coercion) are not critical to the requirements and can be added incrementally.
6. Pydantic and a plugin registry can be revisited if configuration or plugin needs grow (see [Future Enhancements](#11-future-enhancements)).

Tooling decisions (all dev-only, not runtime): `pytest` + `pytest-cov` (>80% coverage target), `black`, `flake8`, `isort`, `mypy`, `bandit`. `click` and `pydantic` were **not** adopted.

---

## 3. Final Architecture

### 3.1 Project structure

```
project/starter/
├── main.py                  # CLI entry point: argparse, orchestration, exit codes
├── config.py                # AppConfig dataclass (defaults, file/env loading, styles)
├── models.py                # Flashcard, QuizResult, QuizStats dataclasses
├── presentation.py          # TerminalPresenter: input/output and ANSI styling
├── quiz/
│   ├── base.py              # QuizMode ABC (Strategy interface)
│   ├── factory.py           # QuizModeFactory (Factory + registry)
│   ├── sequential_mode.py   # Original order
│   ├── random_mode.py       # Shuffled order
│   ├── adaptive_mode.py     # Re-queue missed cards
│   ├── acronym_mode.py      # [legacy] definition shown, acronym requested
│   ├── definition_mode.py   # [legacy] acronym shown, definition requested
│   └── random_drill.py      # [legacy] mixes the two above
├── utils/
│   └── file_handler.py      # JSON discovery, loading, validation, ANSI stripping
├── data/                    # Sample decks: glossary.json, python_basics.json
├── tests/                   # pytest suite
├── docs/                    # ai_edit_log.md, design_patterns.md, report_template.md
└── requirements.txt         # dev-only dependencies
```

The legacy content-based modes remain in the code and tests but are **not registered** with the factory by `main.py`, so they are not reachable from the CLI (see [decision D4](#10-decision-log-and-design-evolution)).

### 3.2 Module dependencies

```mermaid
graph TD
    main["main.py<br/>orchestration, argparse"]
    config["config.py<br/>AppConfig"]
    models["models.py<br/>Flashcard, QuizResult, QuizStats"]
    fh["utils/file_handler.py<br/>load + validate JSON"]
    pres["presentation.py<br/>TerminalPresenter"]
    factory["quiz/factory.py<br/>QuizModeFactory"]
    base["quiz/base.py<br/>QuizMode ABC"]
    seq["quiz/sequential_mode.py"]
    rnd["quiz/random_mode.py"]
    ada["quiz/adaptive_mode.py"]
    legacy["acronym / definition / random_drill<br/>(legacy, not registered)"]
    data[("data/*.json")]

    main --> config
    main --> fh
    main --> pres
    main --> factory
    main -. registers .-> seq
    main -. registers .-> rnd
    main -. registers .-> ada
    fh --> config
    fh --> models
    fh --> data
    pres --> config
    pres --> models
    factory --> base
    base --> models
    base --> pres
    seq --> base
    rnd --> base
    ada --> base
    legacy --> base

    style main fill:#fff9c4
    style legacy fill:#ffe0b2,stroke-dasharray: 5 5
    style data fill:#fbe9e7
```

`main.py` is the only module that knows the concrete mode classes, and only to register them. Everything else works against `QuizMode`.

### 3.3 Class diagram

```mermaid
classDiagram
    class AppConfig {
        +str data_dir
        +str file_mask
        +str mode
        +Dict styles
        +from_file(path) AppConfig
        +from_env() AppConfig
        +save_to_file(path)
        +get_style(key) str
        +merge(other) AppConfig
    }
    class Flashcard {
        +str term
        +str definition
    }
    class QuizResult {
        +int score
        +int total
        +float duration_seconds
        +List~Flashcard~ missed_cards
    }
    class QuizStats {
        +int total_questions
        +int correct_answers
        +int incorrect_answers
        +float accuracy_percentage
    }
    class QuizMode {
        <<abstract>>
        +run(cards) QuizResult
    }
    class SequentialMode {
        +run(cards) QuizResult
    }
    class RandomMode {
        +run(cards) QuizResult
    }
    class AdaptiveMode {
        +run(cards) QuizResult
    }
    class LegacyModes {
        <<legacy>>
        AcronymMode
        DefinitionMode
        RandomDrill
    }
    class QuizModeFactory {
        +Dict MODES
        +create(name) QuizMode
        +register(name, cls)
        +available_modes() List
        +is_registered(name) bool
    }
    class TerminalPresenter {
        +display_card()
        +display_term()
        +get_user_input(prompt) str
        +display_message(text, style)
        +display_error(msg)
        +display_result(result)
        +prompt_yes_no(question) bool
    }

    QuizMode <|-- SequentialMode
    QuizMode <|-- RandomMode
    QuizMode <|-- AdaptiveMode
    QuizMode <|-- LegacyModes
    QuizModeFactory ..> QuizMode : registry of
    QuizMode --> TerminalPresenter : uses
    TerminalPresenter --> AppConfig : styles from
    QuizMode ..> Flashcard : quizzes
    QuizMode ..> QuizResult : returns
    QuizResult o-- Flashcard : missed_cards
```

### 3.4 Runtime flow

```mermaid
sequenceDiagram
    actor User
    participant Main as main.py
    participant Cfg as AppConfig
    participant FH as file_handler
    participant Fac as QuizModeFactory
    participant Mode as QuizMode (strategy)
    participant UI as TerminalPresenter

    User->>Main: python main.py -m adaptive -f deck.json
    Main->>Fac: register(sequential, random, adaptive)
    Main->>Cfg: defaults + CLI overrides
    Main->>FH: load_flashcards(config)
    FH-->>Main: List[Flashcard] (validated)
    Main->>UI: TerminalPresenter(config)
    Main->>Fac: MODES[config.mode]
    Fac-->>Main: mode class
    Main->>Mode: mode_class(presenter).run(cards)
    loop each card (adaptive: until queue empty)
        Mode->>UI: display question
        UI-->>Mode: user answer
        Mode->>Mode: compare (case/whitespace-insensitive)
        Mode->>UI: feedback (green / red)
    end
    Mode-->>Main: QuizResult
    Main->>UI: display_result(result)
    Main-->>User: exit code 0 / 1 / 2 / 130
```

### 3.5 Factory and mode registry

```mermaid
flowchart LR
    M["main.py"] -->|"register(name, class)"| R[("QuizModeFactory.MODES")]
    R --- S["sequential → SequentialMode"]
    R --- RN["random → RandomMode"]
    R --- A["adaptive → AdaptiveMode"]
    M -->|"create / lookup(config.mode)"| R
    R -->|registered| OK["mode instance"]
    R -->|unknown| ERR["ValueError listing available modes"]
    style OK fill:#a5d6a7
    style ERR fill:#ef9a9a
```

### 3.6 Adaptive mode algorithm

```mermaid
flowchart TD
    S([Start]) --> Q["queue = copy of cards"]
    Q --> E{"queue empty?"}
    E -- yes --> R(["Return QuizResult"])
    E -- no --> P["pop first card, ask for definition"]
    P --> C{"correct?"}
    C -- yes --> SC["score += 1"] --> E
    C -- no --> MS["add to missed_cards<br/>show correct answer<br/>append card to queue"] --> E
```

`total` is the original deck size, so a card missed several times lowers no more than one point of the final accuracy but still appears in `missed_cards` each time it was missed.

---

## 4. Component Reference

### `main.py`: orchestration

Registers modes, parses CLI arguments (`-f/--file`, `-d/--data-dir`, `--mask`, `-m/--mode`), loads cards, builds the presenter, instantiates the chosen mode with the presenter, runs it and prints results. It contains no quiz logic and no styling.

Exit codes: `0` success, `1` validation/unexpected error, `2` file or directory not found, `130` Ctrl-C.

### `config.py`: `AppConfig`

Dataclass holding `data_dir` (`./data`), `file_mask` (`*.json`), `mode` (`sequential`), `styles` (ANSI codes) and an optional `_file_path` set by `--file`. Provides `from_file`, `from_env`, `save_to_file`, `get_style` and `merge`.

### `models.py`: domain data

`Flashcard(term, definition)`, `QuizResult(score, total, duration_seconds, missed_cards)` and `QuizStats`. All validate in `__post_init__`.

### `utils/file_handler.py`: loading and validation

`load_flashcards(config)` loads either a single file (`--file`) or every file in `data_dir` matching `file_mask` (sorted). Accepts an array of cards or `{"cards": [...]}`. Validates that each card has non-empty `term` and `definition`, and strips ANSI escape sequences from card text so untrusted decks cannot inject terminal control codes.

### `quiz/base.py`: `QuizMode` (Strategy interface)

Abstract class with a single abstract method `run(cards) -> QuizResult`. The constructor takes an optional presenter. Modes raise `ValueError` on an empty deck.

### Concrete modes

| Mode | Ordering | Notes |
|------|----------|-------|
| `SequentialMode` | Original order | Deterministic |
| `RandomMode` | Shuffled copy | Never mutates the caller's list |
| `AdaptiveMode` | Queue; missed cards re-appended | Repeats until all answered correctly |

Answer matching is case-insensitive and whitespace-tolerant.

### `quiz/factory.py`: `QuizModeFactory`

A class-level registry `MODES: Dict[str, Type[QuizMode]]` with `register`, `create`, `available_modes` and `is_registered`. Unknown or empty names raise `ValueError` with the list of available modes. Duplicate registration is rejected.

### `presentation.py`: `TerminalPresenter`

All terminal I/O: question display with progress ("Card N/Total"), input (handles EOF), coloured feedback, error output, result summary (score, duration, missed cards) and config-driven styling via `_apply_style`.

---

## 5. Design Patterns and SOLID

### Strategy: quiz modes

`QuizMode` defines the contract; each mode is an interchangeable ordering strategy chosen at runtime. This removes `if/elif` chains over modes and makes each algorithm independently testable.

### Factory and registry: mode creation

`QuizModeFactory` maps names to classes and centralises error handling. Adding a mode is a registration, not a change to orchestration code.

### Configuration as data

Colours, paths and default mode live in `AppConfig`, not in the code that uses them.

### SOLID

| Principle | How it is applied |
|-----------|-------------------|
| **S**ingle responsibility | One job per module: loading (`file_handler`), UI (`presentation`), config, mode selection (`factory`), one ordering strategy per mode file |
| **O**pen/closed | New modes are added by new file + registration; `main.py` logic is unchanged |
| **L**iskov substitution | Every `QuizMode` honours `run(cards) -> QuizResult`; callers never branch on the concrete type |
| **I**nterface segregation | Modes need only `run()`; the presenter needs only config styles and `Flashcard` fields |
| **D**ependency inversion | `main.py` and the factory depend on `QuizMode`; the presenter is injected into modes rather than created by them |

---

## 6. Configuration and Data Loading

### CLI

```bash
python main.py [-m sequential|random|adaptive] [-f FILE | -d DIR] [--mask GLOB]
```

`--file` takes precedence over `--data-dir`.

### Precedence

```mermaid
flowchart LR
    D["AppConfig defaults"] --> F["config file<br/>(AppConfig.from_file)"] --> E["env vars<br/>(AppConfig.from_env)"] --> C["CLI flags"]
    style C fill:#a5d6a7
```

The CLI always wins. **Current state:** `main.py` applies defaults then CLI flags. `from_file`, `from_env` and `merge` are implemented and tested in `AppConfig` but are not yet called by `main.py`, so `config.json` and the `FLASHCARD_*` variables (`FLASHCARD_DATA_DIR`, `FLASHCARD_FILE_MASK`, `FLASHCARD_MODE`) only take effect for code that uses `AppConfig` directly.

### Defaults

```python
data_dir  = "./data"
file_mask = "*.json"
mode      = "sequential"
styles    = {"prompt": "\033[94m", "correct": "\033[92m", "incorrect": "\033[91m",
             "reset": "\033[0m",  "header": "\033[1;36m"}
```

### Deck formats

```json
[ {"term": "API", "definition": "Application Programming Interface"} ]
```
```json
{ "cards": [ {"term": "API", "definition": "Application Programming Interface"} ] }
```

---

## 7. Error Handling and Edge Cases

| Scenario | Handling |
|----------|----------|
| Data directory or `--file` missing | `FileNotFoundError` → message on stderr, exit 2 |
| Malformed JSON | Decode error re-raised as `ValueError` naming the file |
| Missing or empty `term` / `definition` | `ValueError` naming the file, index and field |
| No files match the mask / no cards loaded | `ValueError` with directory and mask |
| Empty deck passed to a mode | `ValueError` before the quiz starts |
| Unknown mode name | `ValueError` listing available modes |
| EOF on input (piped stdin) | Presenter handles it; quiz ends gracefully |
| Ctrl-C | "Quiz cancelled" on stderr, exit 130 |
| ANSI escape sequences in deck text | Stripped on load |

Specific exception types are caught (no bare `except:` in the loading path); messages go to stderr without tracebacks.

---

## 8. Extending the Application

### Add a quiz mode

```python
# quiz/spaced_mode.py
class SpacedMode(QuizMode):
    def run(self, cards: List[Flashcard]) -> QuizResult:
        ...
```

Then in `main.py`:

```python
QuizModeFactory.register("spaced", SpacedMode)
```

The mode is now available as `--mode spaced`. Add tests in `tests/`.

### Add a data source

Extend `utils/file_handler.py` (for example CSV or YAML). Modes only see `List[Flashcard]`, so they are unaffected.

### Change styling

Edit `AppConfig.styles`; the presenter picks the change up.

---

## 9. Testing and Quality

| Test file | Focus |
|-----------|-------|
| `test_flashcard_loader.py` | Loading, both formats, validation, I/O errors |
| `test_quiz_modes.py` | Factory registration, mode scoring, adaptive re-queue |
| `test_integration.py` | Whole-session flows, edge cases |
| `test_config.py` | Config load/save/merge |
| `test_presentation.py` | Output formatting and styling |
| `test_factory.py` | Factory behaviour and errors |
| `test_acronym_mode.py`, `test_definition_mode.py`, `test_random_drill.py` | Legacy modes |

Standards: PEP 8, full type hints, docstrings on modules, classes and functions, `black`, `flake8` and `mypy` clean, coverage target above 80%. Run `python -m pytest --cov=.` from `project/starter` for current figures.

---

## 10. Decision Log and Design Evolution

| # | Decision | Alternatives | Rationale |
|---|----------|--------------|-----------|
| D1 | Standard-library-only stack (Option 1) | Click (Opt. 2), Click + Pydantic (Opt. 3) | Zero dependencies, explicit flow, enough extensibility |
| D2 | Strategy pattern for quiz modes | Conditionals in `main.py` | Open/closed; each algorithm tested alone |
| D3 | Factory with a mutable registry (`register`) | Static `MODES` dict inside the factory; plugin auto-discovery | Avoids the factory importing every mode; modes are registered by the composition root; discovery is over-engineered |
| D4 | Modes differ by **card ordering** (sequential / random / adaptive) | Original **content-based** modes (acronym, definition, random drill) | The specification asks for ordering strategies; content type is a separate concern. Legacy modes kept for backward compatibility but unregistered |
| D5 | Loader lives in `utils/file_handler.py` | `loader.py` at the project root | Keeps the root to entry points; groups helpers |
| D6 | Defaults changed to `./data` and `sequential` | `./decks` and `acronym` | Matches shipped sample decks and the new default mode |
| D7 | Strip ANSI sequences from deck text | Trust deck content | Decks are user-supplied files; prevents terminal escape injection |
| D8 | Presenter injected into modes | Modes call `print`/`input` directly | Testable without a terminal; single place for styling |
| D9 | Config-driven ANSI styling in `AppConfig` | `styles.json` + separate interpreter; colour library | Fewer moving parts; no dependency |

### How the design evolved

The initial design (Option 1) paired content-based modes with a root-level `loader.py`. During implementation, requirements review led to two realignments, summarised below.

```mermaid
flowchart LR
    subgraph Before["Initial design"]
        direction TB
        B1["modes by question content:<br/>acronym, definition, random drill"]
        B2["loader.py at project root"]
        B3["defaults: ./decks, mode=acronym"]
    end
    subgraph After["Current design"]
        direction TB
        A1["modes by card ordering:<br/>sequential, random, adaptive"]
        A2["utils/file_handler.py"]
        A3["defaults: ./data, mode=sequential"]
    end
    B1 -->|D4| A1
    B2 -->|D5| A2
    B3 -->|D6| A3
    style Before fill:#ffebee
    style After fill:#e8f5e9
```

Original phased plan versus what was built:

| Phase | Plan | Outcome |
|-------|------|---------|
| 1. Core MVP | Models, loader, base, one mode, factory, presenter, config, main | Done |
| 2. Extended modes | Definition and random-drill modes | Built, then superseded by ordering-based modes (D4) |
| 3. Config and file loading | Config file, env vars, glob masks | Masks and `--file` done; config file/env support implemented in `AppConfig` but not wired into `main.py` |
| 4. Results tracking, spaced review | Persist history, SRS mode | Not started (see below) |

---

## 11. Future Enhancements

All fit the existing Strategy/Factory seams without changing core abstractions.

1. Wire `AppConfig.from_file` / `from_env` / `merge` into `main.py` (config file, env vars, then CLI).
2. Spaced-repetition mode with persisted results (`result_store.py`).
3. Session statistics and a "retry missed cards" review step.
4. Category tags and difficulty weighting on cards.
5. Additional input formats (CSV, YAML).
6. Revisit Click or Pydantic only if CLI or configuration complexity outgrows `argparse` and dataclasses.

---

## References

- Strategy and Factory patterns: Gamma et al., *Design Patterns*
- PEP 8 (style) and PEP 484 (type hints)
- Python `argparse`, `dataclasses`, `json`, `glob`: standard library documentation
- pytest and pytest-cov
- Supporting docs: `project/starter/docs/design_patterns.md`
