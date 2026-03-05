"""
Adaptive Difficulty Engine.
Adjusts user difficulty level based on recent performance.
"""
from sqlalchemy.orm import Session
from app.models.user import User
from app.models.analytics import UserPerformance
from app.models.exam import ExamSession, ExamStatus
from typing import Dict, Optional


# Thresholds for leveling up or down
LEVEL_UP_ACCURACY = 0.75    # 75%+ → level up
LEVEL_DOWN_ACCURACY = 0.45  # <45% → level down
MIN_QUESTIONS_FOR_ADAPTATION = 10  # Need at least 10 Qs to adapt


def update_user_difficulty(db: Session, user_id: int, exam_type: str) -> int:
    """
    Recalculate user's difficulty level based on recent performance.
    Returns new difficulty level (1-5).
    """
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        return 3

    # Look at last 3 completed exam sessions
    recent_sessions = (
        db.query(ExamSession)
        .filter(
            ExamSession.user_id == user_id,
            ExamSession.exam_type == exam_type,
            ExamSession.status == ExamStatus.COMPLETED,
        )
        .order_by(ExamSession.submitted_at.desc())
        .limit(3)
        .all()
    )

    if not recent_sessions:
        return user.current_difficulty_level

    # Calculate weighted accuracy (more recent = more weight)
    total_correct = sum(s.correct_count or 0 for s in recent_sessions)
    total_attempted = sum(
        (s.correct_count or 0) + (s.wrong_count or 0)
        for s in recent_sessions
    )

    if total_attempted < MIN_QUESTIONS_FOR_ADAPTATION:
        return user.current_difficulty_level

    accuracy = total_correct / total_attempted
    current_level = user.current_difficulty_level

    if accuracy >= LEVEL_UP_ACCURACY and current_level < 5:
        new_level = min(5, current_level + 1)
    elif accuracy < LEVEL_DOWN_ACCURACY and current_level > 1:
        new_level = max(1, current_level - 1)
    else:
        new_level = current_level

    # Update user
    user.current_difficulty_level = new_level
    user.overall_accuracy = accuracy
    db.commit()

    return new_level


def update_topic_performance(
    db: Session,
    user_id: int,
    exam_type: str,
    topic_results: Dict[str, Dict],
):
    """Update per-topic performance metrics after an exam."""
    for topic_key, results in topic_results.items():
        subject, topic = topic_key.split("::") if "::" in topic_key else ("Unknown", topic_key)

        perf = (
            db.query(UserPerformance)
            .filter(
                UserPerformance.user_id == user_id,
                UserPerformance.exam_type == exam_type,
                UserPerformance.subject == subject,
                UserPerformance.topic == topic,
            )
            .first()
        )

        if not perf:
            perf = UserPerformance(
                user_id=user_id,
                exam_type=exam_type,
                subject=subject,
                topic=topic,
            )
            db.add(perf)

        perf.total_attempted += results.get("attempted", 0)
        perf.total_correct += results.get("correct", 0)
        perf.total_wrong += results.get("wrong", 0)
        if perf.total_attempted > 0:
            perf.accuracy = perf.total_correct / perf.total_attempted

    db.commit()


def get_weak_topics(db: Session, user_id: int, exam_type: str, limit: int = 10):
    """Return user's weakest topics sorted by accuracy."""
    perfs = (
        db.query(UserPerformance)
        .filter(
            UserPerformance.user_id == user_id,
            UserPerformance.exam_type == exam_type,
            UserPerformance.total_attempted >= 3,
        )
        .order_by(UserPerformance.accuracy.asc())
        .limit(limit)
        .all()
    )
    return perfs


def predict_exam_score(db: Session, user_id: int, exam_type: str) -> Dict:
    """Predict exam score based on historical performance."""
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        return {}

    accuracy = user.overall_accuracy
    difficulty_level = user.current_difficulty_level

    if exam_type == "NEET":
        max_score = 720
        # Heuristic: difficulty level + accuracy → predicted score
        base = accuracy * max_score * 0.85
        difficulty_bonus = (difficulty_level - 1) * 20
        predicted = min(max_score, int(base + difficulty_bonus))
        # Percentile estimate
        percentile = min(99.9, accuracy * 100 * 0.9)
    else:
        max_score = 100
        base = accuracy * max_score * 0.85
        difficulty_bonus = (difficulty_level - 1) * 4
        predicted = min(max_score, round(base + difficulty_bonus, 2))
        percentile = min(99.9, accuracy * 100 * 0.9)

    return {
        "predicted_score": predicted,
        "max_score": max_score,
        "accuracy_percent": round(accuracy * 100, 2),
        "difficulty_level": difficulty_level,
        "percentile": round(percentile, 2),
    }
