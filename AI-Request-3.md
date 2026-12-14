Please create a new document selected Architecture option 1 and note the decisions made why this was selected uses the following detail to guide the deliverable.
<role>
    Senior Python developer following SOLID principles
</role>
<task>
    1.Update the existing ARCHITECTURE.md document.
    Detail the modules architecture for a Flashcard quizzer application based on option 1
</task>
<context>
    <application_type>Command-line expense tracking and reporting tool</application_type>
    <tech_stack>Python 3.15+, standard library only, JSON Input Files for flash card</tech_stack>
</context>
<architectural>
- Follow SOLID principles explicitly (especially Open/Closed for extensibility)
- Use Strategy pattern for different report types
- Separate concerns: data loading, processing, display
- Each module should be independently testable
- Maximum 200 lines per module
</architectural>
</requirements>
<deliverables>
Provide:
1. Detailed-level architecture with module names and responsibilities.
2. Specific design patterns to use and why they fit.
3. Memaid Class Diagram showing methods and attributes.
4. Memaid Module dependency diagram showing data flow through the modules.
5. Detail configuration 
    - of input files to application and how new quizzes are added
    - how the directory containing the configuration and quizzer Flashcard data is defined.
6. Detail the design decisions.
7. File/folder structure
8. Please ensure that you keep notes updated, with the requests I have made and the responses you have made in the following logs :
    - /voc/work/claude-request-formated.md
    - /voc/work/claude-request.log
</deliverables>
