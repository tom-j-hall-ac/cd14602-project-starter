<ai_code_review>
- `ai_edit_log.md` includes specific examples of AI-generated code I evaluated.
- `ai_edit_log.md` shows cases where I modified AI-generated code.
- `ai_edit_log.md` shows at least one case where I rejected or replaced a poor AI suggestion.
</ai_code_review>

<code_quality_standards>
- Code follows PEP 8 style guidelines.
- Linting passes without errors.
- Code includes proper error handling.
- Code validates user input and file/data input appropriately.
- Functions and modules are readable and maintainable.
- Functions have appropriate docstrings.
- Variable and function names are descriptive.
</code_quality_standards>

<functional_application>
- The application runs successfully.
- The application extends the starter code rather than remaining mostly unchanged.
- The application has a clear purpose.
- The application includes at least 3 meaningful features beyond a minimal implementation.
- Features work together coherently.
- AI assistance was used throughout development, not just once.
</functional_application>

<design_patterns>
- At least 1 design pattern from the course/project guidance is implemented.
- The pattern serves a real purpose in the design.
- The pattern is implemented correctly.
- The pattern improves maintainability or extensibility.
- My final report explains why I chose this pattern.
</design_patterns>

<unit_testing>
- Tests run successfully with `pytest`.
- Test coverage is greater than 80%.
- Tests cover core application behavior.
- Tests cover edge cases.
- Tests cover error conditions.
- Tests include AI-generated code, not just hand-reviewed code.
- Test names clearly describe what is being tested.
</unit_testing>

<ai_generated_code_validation>
- I tested all AI-generated code thoroughly.
- `ai_edit_log.md` documents issues found in AI-generated code.
- `ai_edit_log.md` shows how I fixed or rejected problematic AI output.
- I can explain why the final implementation is better than the original AI suggestion.
</ai_generated_code_validation>

<ai_interaction_log>
- `ai_edit_log.md` is complete.
- It includes at least 5 meaningful AI interactions.
- It documents the prompts I used.
- It documents the AI responses I received.
- It explains my decision-making process.
- It includes both successful and unsuccessful AI interactions where relevant.
</ai_interaction_log>

<final_report>
- I used the provided report template.
- All sections of the template are completed.
- The report explains how I used AI during development.
- The report reflects on what I learned about working with AI tools.
- The report is between 1000 and 1500 words.
- The report demonstrates understanding of the project and course concepts.
</final_report>

<readme_updates>
- `README.md` describes the current version of the application.
- Setup instructions are complete and accurate.
- Usage examples are included.
- Features are clearly documented.
- Dependencies and installation requirements are documented.
</readme_updates>

<data_handling>
- The app loads flashcards from JSON.
- The app supports array format input.
- The app supports object format input.
- The app validates JSON structure.
- Missing or malformed files are handled gracefully with helpful messages.
</data_handling>

<quiz_behavior>
- The app presents the front of each card.
- The app accepts user text input.
- Answers are checked case-insensitively against the back of the card.
- The app gives immediate correct/incorrect feedback.
</quiz_behavior>

<quiz_modes>
- Sequential mode works.
- Random mode works.
- Adaptive mode works.
- Adaptive mode prioritizes previously missed cards in a meaningful way.
</quiz_modes>

<session_stats>
- End-of-session stats are shown.
- Stats include total questions.
- Stats include accuracy percentage.
- Stats include missed terms or equivalent review information.
</session_stats>

<cli_requirements>
- The app uses `argparse`.
- File selection flag works.
- Mode selection flag works.
- Stats-related flag works if required by my implementation/instructions.
- CLI behavior is clear and usable.
</cli_requirements>

<final-checks>
- The project runs from a clean setup using my documented instructions.
- Required files are present.
- No placeholder text remains in documentation.
- No obviously dead or unused code remains.
- No raw tracebacks appear during normal expected error scenarios.
- Coverage evidence is included.
- Linting/code quality evidence is included if expected.
- I have checked the project against both the rubric and the project instructions.
- I would be able to explain my architecture, pattern choice, and AI review decisions to a reviewer.
</final-checks>
