I'm ready to move complete code generation.
Please complete coding on classess and the tests yet to be implemented.
<role>
Senior Python developer implementing planned architecture
</role>
<activity-log>
Please ensure that you keep notes updated, with the requests I have made and the responses you have made in the following logs :
    - /voc/work/claude-request-formated.md
    - /voc/work/claude-request.log
<activity-log>
<Design>
Please use the detailed design defined in /voc/work/ARCHITECTURE.md
<Design>
<constraints>
- Python standard library only
- Module should be under 150 lines
- Follow PEP 8 style guide
- No external dependencies
- Don't refactor existing implemented classes unless there is an error causing a program bug.
- Don't change skeleton classes other than those implementations requested.
</constraints>
<code_quality>
- Keep the module, class and method docstrings already in the file
- Full type hints on all signatures
</code_quality>
<Definition-of-done>
Your project is complete when:
1. You can run python main.py -m adaptive -f data/python_basics.json and play a full game.
2. The code uses the Strategy and Factory patterns (checked by inspecting quiz_engine.py).
3. All tests pass, and flake8 reports no linting errors.
</Definition-of-done>
