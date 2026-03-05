"""
Adaptive Difficulty System
Level 1: Very Easy  - User accuracy < 40%
Level 2: Easy       - User accuracy 40-55%
Level 3: Moderate   - User accuracy 55-70%
Level 4: Exam Level - User accuracy 70-85%
Level 5: Hard       - User accuracy > 85%
"""
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func

from app.models import User, QuestionAttempt, ExamSession


LEVEL_THRESHOLDS = [
    (0.0,  0.40,  1),  # < 40% → Level 1
    (0.40, 0.55,  2),  # 40-55% → Level 2
    (0.55, 0.70,  3),  # 55-70% → Level 3
    (0.70, 0.85,  4),  # 70-85% → Level 4
    (0.85, 1.01,  5),  # > 85% → Level 5
]


async def update_adaptive_level(db: AsyncSession, user_id: int, result: dict):
    """Recalculate and update user's adaptive difficulty level after exam."""
    # Get last 5 sessions accuracy
    sessions_result = await db.execute(
        select(ExamSession)
        .where(ExamSession.user_id == user_id, ExamSession.status == "completed")
        .order_by(ExamSession.completed_at.desc())
        .limit(5)
    )
    sessions = sessions_result.scalars().all()

    if not sessions:
        return

    # Calculate weighted average accuracy (recent sessions weighted more)
    total_weight = 0
    weighted_accuracy = 0
    for i, session in enumerate(sessions):
        weight = len(sessions) - i  # Most recent gets highest weight
        if session.total_questions > 0:
            accuracy = session.correct_count / session.total_questions
            weighted_accuracy += accuracy * weight
            total_weight += weight

    if total_weight == 0:
        return

    avg_accuracy = weighted_accuracy / total_weight

    # Determine new level
    new_level = 3  # Default moderate
    for lower, upper, level in LEVEL_THRESHOLDS:
        if lower <= avg_accuracy < upper:
            new_level = level
            break

    # Update user level (smooth transition - max 1 level change)
    user_result = await db.execute(select(User).where(User.id == user_id))
    user = user_result.scalar_one_or_none()
    if user:
        current_level = user.current_level
        if new_level > current_level:
            user.current_level = min(current_level + 1, 5)
        elif new_level < current_level:
            user.current_level = max(current_level - 1, 1)
        await db.flush()


async def get_recommended_difficulty(db: AsyncSession, user_id: int, subject: str) -> int:
    """Get recommended difficulty for a specific subject based on recent performance."""
    result = await db.execute(
        select(
            func.avg(QuestionAttempt.is_correct.cast(db.dialect.colspecs.get(type(True), type(True))))
        )
        .join(QuestionAttempt.question)
        .where(QuestionAttempt.user_id == user_id)
        .limit(20)
    )
    # Simplified: return user's global level
    user_result = await db.execute(select(User).where(User.id == user_id))
    user = user_result.scalar_one_or_none()
    return user.current_level if user else 3
