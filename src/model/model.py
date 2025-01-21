from enum import Enum
from typing import List
from pydantic import BaseModel, Field
from uuid import uuid4

class QuestionType(str, Enum):
    MULTIPLE_CHOICE = "multiple-choice"
    NUMERIC = "numeric"

class TopicType(str, Enum):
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

class Option(BaseModel):
    id: int
    text: str

class QuestionData(BaseModel):
    type: QuestionType
    question: str
    correct_answer: str
    options: List[Option] = Field(default_factory=list)

class Solution(BaseModel):
    format: str
    explanation: str

class Metadata(BaseModel):
    grade: str
    subject: str
    topic: TopicType
    marks: int
    points: int
    image: str

class Question(BaseModel):
    question_data: QuestionData
    solution: Solution
    metadata: Metadata
    id: str = Field(default_factory=lambda: str(uuid4()))
    schema_version: float

class Questions(BaseModel):
    questions: list[Question]