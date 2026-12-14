I'm ready to move into code generation.
1. Please ensure that you keep notes updated, with the requests I have made and the responses you have made in the following logs :
    - /voc/work/claude-request-formated.md
    - /voc/work/claude-request.log
2. Please implement the TerminalPresenter and AppConfig classes and tests that prove the logic of these classes.
3. For all other classes please implement skeleton methods for with documentation for all exposed methods used by dependencies.
<role>
Senior Python developer implementing planned architecture
</role>
<Design>
Please use the detailed design defined in /voc/work/ARCHITECTURE.md
<Design>
<constraints>
- Python standard library only
- Module should be under 150 lines
- Follow PEP 8 style guide
- No external dependencies
</constraints>
<code_quality>
- Keep the module, class and method docstrings already in the file
- Full type hints on all signatures
- Use the class constant REQUIRED_COLUMNS
- Extract validation logic to private helper method
</code_quality>
