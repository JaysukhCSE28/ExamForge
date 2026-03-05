from sqlalchemy import Column, Integer, String, Boolean, DateTime, Float, Text
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.db.database import Base


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    email = Column(String(255), unique=True, index=True, nullable=False)
    username = Column(String(100), unique=True, index=True, nullable=False)
    hashed_password = Column(String(255), nullable=False)
    full_name = Column(String(255))
    is_active = Column(Boolean, default=True)
    is_admin = Column(Boolean, default=False)
    target_exam = Column(String(20), default="NEET")  # NEET or GATE
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    # Adaptive difficulty tracking
    current_difficulty_level = Column(Integer, default=1)
    total_questions_attempted = Column(Integer, default=0)
    total_correct = Column(Integer, default=0)
    overall_accuracy = Column(Float, default=0.0)

    # Relationships
    exam_sessions = relationship("ExamSession", back_populates="user")
    user_performances = relationship("UserPerformance", back_populates="user")
