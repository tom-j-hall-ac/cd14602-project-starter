Please report on the deviations from the following . Do not make any changes other than creating a deviation.md report.
<Project-Structure>
Provided is  a project repository containing the following skeleton. In the provided workspace it is at /voc/work/project/starter. Do not delete the folder structure, as your AI agent needs this organization to separate concerns effectively.

main.py: 
data/: Contains two sample decks, glossary.json (array format) and python_basics.json (object format). Add your own decks here too.
utils/: For helper modules (you will generate file_handler.py here).
tests/: AI is to fill this with pytest cases.
docs/: Contains your AI Interaction Log (ai_edit_log.md) and the final report template (report_template.md). You must update the log as you work.
.claude/ or .env: Configuration files for your AI tools.
</Project-Structure>

<Requirement>
    <loading>
        Create a system to load and validate flashcard data.
        The app must support JSON input in two formats:
        Array Format: A simple list of objects [{"front": "...", "back": "..."}].
        Object Format: A wrapper object {"cards": [...]}.
        Error Handling: If the JSON is malformed or missing fields, the app must catch the error and print a friendly message (no raw Python tracebacks).
    </loading>
    <Core-logic>
        Phase 2: Core Logic & Design Patterns
        Implement the quiz engine using the Strategy Pattern.
        The Logic: You need three distinct ways to serve questions:
        SequentialMode: Order 1, 2, 3...
        RandomMode: Shuffled order.
        AdaptiveMode: Prioritize cards the user gets wrong.
        Implement a QuizMode abstract base class. Then create three classes that inherit from it. Use a Factory Pattern to select the correct mode based on user input.
    </Core-logic>
    <User-Interface>
        Use argparse to handle flags like -f (file), -m (mode), and --stats.
        Display text colors (Green for correct, Red for incorrect).
        Allow the user to type "exit" or press Ctrl+C to quit gracefully without errors.
    </User-Interface>
    <Testing>
        A. Data Loader Tests (test_flashcard_loader.py)
        - test_load_valid_flashcards_array: Does it load a list correctly?
        - test_load_invalid_json: Does it gracefully handle bad syntax?
        - test_load_missing_required_field: Does it reject cards without a "Back"?
        B. Quiz Logic Tests (test_quiz_modes.py)
        - test_quiz_mode_factory: Does the factory return the correct class object?
        - test_adaptive_mode_behavior: Does it actually repeat incorrect questions?
        C. Integration Tests (test_integration.py)
        - test_full_session: Simulate a user answering 3 questions and checking the final stats calculation.
        D. 
            python -m pytest --cov=. --cov-report=html
            Target: >80% code coverage.
    </Testing>

</Requirement>

<constraints>
    Dont change any code or configuration files
</constraints>

