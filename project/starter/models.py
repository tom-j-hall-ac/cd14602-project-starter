"""Domain data structures for Flashcard Quizzer.

Defines Flashcard, QuizResult, and QuizStats dataclasses with
validation and type hints.
"""

from dataclasses import dataclass, field
from typing import List


@dataclass
class Flashcard:
    """Represents a single flashcard.

    Attributes:
        term: The acronym or primary concept.
        definition: Full definition or description.
    """

    term: str
    definition: str

    REQUIRED_COLUMNS = {"term", "definition"}

    def __post_init__(self) -> None:
        """Validate flashcard fields are non-empty strings."""
        if not self.term or not isinstance(self.term, str):
            raise ValueError("Flashcard 'term' must be a non-empty string")
        if not self.definition or not isinstance(self.definition, str):
            raise ValueError("Flashcard 'definition' must be a non-empty string")


@dataclass
class QuizResult:
    """Results of a completed quiz session.

    Attributes:
        score: Number of correct answers.
        total: Total number of questions asked.
        duration_seconds: Time taken to complete quiz.
        missed_cards: List of flashcards answered incorrectly.
    """

    score: int
    total: int
    duration_seconds: float
    missed_cards: List[Flashcard] = field(default_factory=list)

    def __post_init__(self) -> None:
        """Validate result fields."""
        if not (0 <= self.score <= self.total):
            raise ValueError("Score must be between 0 and total")
        if self.total < 0:
            raise ValueError("Total must be non-negative")
        if self.duration_seconds < 0:
            raise ValueError("Duration must be non-negative")


@dataclass
class QuizStats:
    """Statistics summary for a quiz session.

    Attributes:
        total_questions: Total number of questions in the quiz.
        correct_answers: Number of questions answered correctly.
        incorrect_answers: Number of questions answered incorrectly.
        accuracy_percentage: Percentage of correct answers.
    """

    total_questions: int
    correct_answers: int
    incorrect_answers: int
    accuracy_percentage: float

    def __post_init__(self) -> None:
        """Validate stats fields."""
        if self.total_questions < 0:
            raise ValueError("Total questions must be non-negative")
        if not (0 <= self.correct_answers <= self.total_questions):
            raise ValueError("Correct answers must be 0 to total")
        if not (0 <= self.incorrect_answers <= self.total_questions):
            raise ValueError("Incorrect answers must be 0 to total")
        if not (0 <= self.accuracy_percentage <= 100):
            raise ValueError("Accuracy percentage must be 0-100")
