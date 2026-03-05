from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime
from app.models.question import ExamType, QuestionType


class QuestionCreate(BaseModel):
    exam_type: ExamType
    question_type: QuestionType = QuestionType.MCQ
    subject: str
    topic: str
    sub_topic: Optional[str] = None
    difficulty_level: int = Field(3, ge=1, le=5)
    question_text: str
    option_a: Optional[str] = None
    option_b: Optional[str] = None
    option_c: Optional[str] = None
    option_d: Optional[str] = None
    correct_answer: str
    explanation: Optional[str] = None
    marks: float = 4.0
    negative_marks: float = 1.0
    source: Optional[str] = None


class QuestionResponse(BaseModel):
    id: int
    exam_type: str
    question_type: str
    subject: str
    topic: str
    sub_topic: Optional[str]
    difficulty_level: int
    question_text: str
    option_a: Optional[str]
    option_b: Optional[str]
    option_c: Optional[str]
    option_d: Optional[str]
    correct_answer: Optional[str] = None  # Hidden during exam
    explanation: Optional[str] = None
    ai_explanation: Optional[str] = None
    marks: float
    negative_marks: float
    is_approved: bool
    times_attempted: int
    created_at: datetime

    class Config:
        from_attributes = True


class QuestionPublic(BaseModel):
    """Question without answer - for exam interface."""
    id: int
    exam_type: str
    question_type: str
    subject: str
    topic: str
    difficulty_level: int
    question_text: str
    option_a: Optional[str]
    option_b: Optional[str]
    option_c: Optional[str]
    option_d: Optional[str]
    marks: float
    negative_marks: float

    class Config:
        from_attributes = True


class QuestionFilter(BaseModel):
    exam_type: Optional[ExamType] = None
    subject: Optional[str] = None
    topic: Optional[str] = None
    difficulty_level: Optional[int] = None
    question_type: Optional[QuestionType] = None
    is_approved: Optional[bool] = None
    page: int = 1
    page_size: int = 20
