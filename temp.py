from enum import Enum
from dataclasses import dataclass, field
from typing import List
import uuid

class QuestionType(Enum):
    MULTIPLE_CHOICE = "multiple-choice"
    NUMERIC = "numeric"

class TopicType(Enum):
    FUNCTIONS = "Functions"
    NUMBER_PATTERNS = "Number Patterns, Sequences & Series"
    FINANCE = "Finance, Growth & Decay"
    ALGEBRA = "Algebra"
    DIFFERENTIAL_CALCULUS = "Differential Calculus"
    PROBABILITY = "Probability"
    EUCLIDEAN_GEOMETRY = "Euclidean Geometry and Measurement"
    ANALYTICAL_GEOMETRY = "Analytical Geometry"
    TRIGONOMETRY = "Trigonometry"
    STATISTICS = "Statistics"

@dataclass
class Option:
    """Represents a multiple choice option"""
    id: int
    text: str

@dataclass
class QuestionData:
    """
    Represents the core question data including type, content, options and answer
    
    Prompt Guidelines:
    - Question text should be in LaTeX format with equations wrapped in $$ delimiters
    - For multiple choice, always provide exactly 4 options
    - Options should use LaTeX formatting for mathematical expressions
    - Correct answer should be derived from the marking guide/memo
    - For multiple choice: correct_answer is the option id
    - For numeric: correct_answer is the value to 3 significant digits
    """
    type: QuestionType
    question: str
    correct_answer: str
    options: List[Option] = field(default_factory=list)

@dataclass
class Solution:
    """
    Represents the solution and explanation
    
    Prompt Guidelines:
    - Use LaTeX format for mathematical content
    - Format equations with $$ delimiters
    - Each step should be on a new line
    - Include explanatory text between steps
    - If no mathematical expressions are needed, use plain text
    - Follow the marking guide's logic but enhance readability
    Example LaTeX formatting:
    $$ 2x + 5 = 13 $$
    Subtract 5 from both sides:
    $$ 2x = 13 - 5 = 8 $$
    """
    format: str = "latex"
    explanation: str = ""

@dataclass
class Metadata:
    """
    Contains question metadata
    
    Prompt Guidelines:
    - Grade should be formatted as 'Grade X'
    - Subject should be the core subject name only (e.g., 'Mathematics')
    - Topic must be one of the predefined TopicType values
    - Points are marks multiplied by 10
    - Leave image blank unless specifically provided
    """
    grade: str
    subject: str
    topic: TopicType
    marks: int
    points: int = field(init=False)
    image: str = ""

    def __post_init__(self):
        self.points = self.marks * 10

@dataclass
class Question:
    """
    Main question object that combines all components
    
    Prompt Guidelines:
    - ID is auto-generated as UUID
    - Schema version remains fixed at 1.0
    - Question type must be either multiple-choice or numeric
    - Follow LaTeX formatting standards as shown in examples
    - Ensure all mathematical expressions are properly formatted
    - Extract correct answers from marking guide
    - Enhance explanations for readability while maintaining accuracy
    """
    question_data: QuestionData
    solution: Solution
    metadata: Metadata
    id: str = field(default_factory=lambda: str(uuid.uuid4()))
    schema_version: float = 1.0

# Example usage:
def create_sample_question():
    question_data = QuestionData(
        type=QuestionType.MULTIPLE_CHOICE,
        question="Solve the quadratic equation $$ x^2 + 6x + 8 = 0 $$ What is the larger root?",
        options=[
            Option(1, "10"),
            Option(2, "12"),
            Option(3, "14"),
            Option(4, "16")
        ],
        correct_answer="2"
    )

    solution = Solution(
        explanation="""
        Let's solve this step by step:
        $$ x^2 + 6x + 8 = 0 $$
        Using factorization:
        $$ (x + 2)(x + 4) = 0 $$
        Therefore:
        $$ x = -2 \text{ or } x = -4 $$
        The larger root is -2.
        """
    )

    metadata = Metadata(
        grade="Grade 10",
        subject="Mathematics",
        topic=TopicType.ALGEBRA,
        marks=2
    )

    return Question(question_data, solution, metadata)
