import enum
from sqlalchemy import Column, Integer, String, Boolean, DateTime, Float, Text, Enum
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.db.database import Base


class ExamType(str, enum.Enum):
    NEET = "NEET"
    GATE = "GATE"


class QuestionType(str, enum.Enum):
    MCQ = "MCQ"   # Single correct
    MSQ = "MSQ"   # Multiple select (GATE)
    NAT = "NAT"   # Numerical answer (GATE)


class DifficultyLevel(int, enum.Enum):
    VERY_EASY = 1
    EASY = 2
    MODERATE = 3
    EXAM_LEVEL = 4
    HARD = 5


class Question(Base):
    __tablename__ = "questions"

    id = Column(Integer, primary_key=True, index=True)
    exam_type = Column(Enum(ExamType), nullable=False, index=True)
    question_type = Column(Enum(QuestionType), default=QuestionType.MCQ)
    subject = Column(String(100), nullable=False, index=True)
    topic = Column(String(200), nullable=False, index=True)
    sub_topic = Column(String(200))
    difficulty_level = Column(Integer, default=3, index=True)  # 1-5

    question_text = Column(Text, nullable=False)
    option_a = Column(Text)
    option_b = Column(Text)
    option_c = Column(Text)
    option_d = Column(Text)
    # For MSQ: comma-separated like "A,C"
    # For NAT: "NAT:7.5"
    correct_answer = Column(String(50), nullable=False)

    explanation = Column(Text)
    ai_explanation = Column(Text)  # AI-generated detailed explanation

    marks = Column(Float, default=4.0)
    negative_marks = Column(Float, default=1.0)

    is_approved = Column(Boolean, default=False)
    is_ai_generated = Column(Boolean, default=False)
    source = Column(String(500))  # URL or paper name if scraped

    # AI-predicted difficulty (refined over time)
    ai_difficulty_score = Column(Float)
    times_attempted = Column(Integer, default=0)
    times_correct = Column(Integer, default=0)

    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    @property
    def actual_accuracy(self):
        if self.times_attempted == 0:
            return None
        return self.times_correct / self.times_attempted
