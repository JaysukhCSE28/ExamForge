from sqlalchemy import Column, Integer, String, Boolean, DateTime, Float, JSON, ForeignKey
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.db.database import Base


class UserPerformance(Base):
    """Aggregated per-topic performance for each user."""
    __tablename__ = "user_performances"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    exam_type = Column(String(20), nullable=False)
    subject = Column(String(100), nullable=False)
    topic = Column(String(200), nullable=False)

    total_attempted = Column(Integer, default=0)
    total_correct = Column(Integer, default=0)
    total_wrong = Column(Integer, default=0)
    accuracy = Column(Float, default=0.0)

    # Performance by difficulty level
    difficulty_breakdown = Column(JSON, default={})
    avg_time_seconds = Column(Float, default=0.0)

    # Adaptive difficulty for this topic
    current_difficulty = Column(Integer, default=1)

    last_updated = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())

    user = relationship("User", back_populates="user_performances")
