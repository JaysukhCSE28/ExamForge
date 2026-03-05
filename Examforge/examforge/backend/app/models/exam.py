import enum
from sqlalchemy import Column, Integer, String, Boolean, DateTime, Float, Text, JSON, Enum, ForeignKey
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.db.database import Base


class ExamStatus(str, enum.Enum):
    IN_PROGRESS = "IN_PROGRESS"
    COMPLETED = "COMPLETED"
    TIMED_OUT = "TIMED_OUT"
    ABANDONED = "ABANDONED"


class ExamSession(Base):
    __tablename__ = "exam_sessions"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    exam_type = Column(String(20), nullable=False)  # NEET or GATE
    status = Column(Enum(ExamStatus), default=ExamStatus.IN_PROGRESS)

    # Question IDs and their order
    question_ids = Column(JSON)  # list of question ids
    # User's answers: {question_id: answer}
    answers = Column(JSON, default={})
    # Time spent per question in seconds: {question_id: seconds}
    time_per_question = Column(JSON, default={})
    # Flagged questions: [question_id, ...]
    flagged_questions = Column(JSON, default=[])

    total_questions = Column(Integer)
    duration_seconds = Column(Integer)  # allowed time
    time_remaining_seconds = Column(Integer)

    score = Column(Float)
    max_score = Column(Float)
    correct_count = Column(Integer, default=0)
    wrong_count = Column(Integer, default=0)
    unattempted_count = Column(Integer, default=0)
    negative_marks_total = Column(Float, default=0.0)

    # Section-wise breakdown (JSON): {"Physics": {"correct":10,"wrong":5,...}}
    section_analysis = Column(JSON)

    # Tab-switch / violation tracking
    tab_switch_count = Column(Integer, default=0)
    fullscreen_exit_count = Column(Integer, default=0)

    started_at = Column(DateTime(timezone=True), server_default=func.now())
    submitted_at = Column(DateTime(timezone=True))

    user = relationship("User", back_populates="exam_sessions")
    responses = relationship("QuestionResponse", back_populates="exam_session")


class QuestionResponse(Base):
    __tablename__ = "question_responses"

    id = Column(Integer, primary_key=True, index=True)
    exam_session_id = Column(Integer, ForeignKey("exam_sessions.id"), nullable=False)
    question_id = Column(Integer, ForeignKey("questions.id"), nullable=False)
    user_answer = Column(String(100))
    is_correct = Column(Boolean)
    marks_awarded = Column(Float, default=0.0)
    time_spent_seconds = Column(Integer, default=0)
    is_flagged = Column(Boolean, default=False)

    exam_session = relationship("ExamSession", back_populates="responses")
