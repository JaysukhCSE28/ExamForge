from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func, and_
from typing import Optional, List
from datetime import datetime, timedelta

from app.models import (
    ExamSession, QuestionAttempt, Question,
    UserPerformanceStat, User
)


async def get_dashboard_stats(
    db: AsyncSession,
    user_id: int,
    exam_type: Optional[str] = None
) -> dict:
    # Base session filter
    base_filter = [ExamSession.user_id == user_id, ExamSession.status == "completed"]
    if exam_type:
        base_filter.append(ExamSession.exam_type == exam_type)

    # Total exams
    total_exams_result = await db.execute(
        select(func.count(ExamSession.id)).where(and_(*base_filter))
    )
    total_exams = total_exams_result.scalar() or 0

    # Avg & best score
    scores_result = await db.execute(
        select(
            func.avg(ExamSession.obtained_marks / ExamSession.total_marks * 100),
            func.max(ExamSession.obtained_marks / ExamSession.total_marks * 100),
        ).where(and_(*base_filter, ExamSession.total_marks > 0))
    )
    scores_row = scores_result.one()
    avg_score = round(float(scores_row[0] or 0), 2)
    best_score = round(float(scores_row[1] or 0), 2)

    # Time spent
    time_result = await db.execute(
        select(func.sum(ExamSession.time_spent_seconds)).where(and_(*base_filter))
    )
    total_time = int(time_result.scalar() or 0)

    # Recent sessions
    recent_result = await db.execute(
        select(ExamSession)
        .where(and_(*base_filter))
        .order_by(ExamSession.completed_at.desc())
        .limit(5)
    )
    recent_sessions = [
        {
            "id": s.id,
            "session_name": s.session_name,
            "exam_type": s.exam_type,
            "score_pct": round(s.obtained_marks / s.total_marks * 100, 1) if s.total_marks else 0,
            "obtained_marks": s.obtained_marks,
            "correct": s.correct_count,
            "incorrect": s.incorrect_count,
            "date": s.completed_at.isoformat() if s.completed_at else None,
        }
        for s in recent_result.scalars().all()
    ]

    # User level
    user_result = await db.execute(select(User).where(User.id == user_id))
    user = user_result.scalar_one_or_none()
    current_level = user.current_level if user else 3

    # Score trend (last 30 days)
    score_trend = await get_score_trend(db, user_id, 30, exam_type)

    # Topic accuracy
    topic_acc = await get_topic_accuracy(db, user_id, exam_type, None)
    weak = sorted(topic_acc, key=lambda x: x["accuracy"])[:5]
    strong = sorted(topic_acc, key=lambda x: x["accuracy"], reverse=True)[:5]

    # Subject accuracy
    subject_acc = {}
    for t in topic_acc:
        subj = t["subject"]
        if subj not in subject_acc:
            subject_acc[subj] = {"total": 0, "correct": 0}
        subject_acc[subj]["total"] += t["attempted"]
        subject_acc[subj]["correct"] += t["correct"]
    subject_accuracy = {
        subj: round(v["correct"] / v["total"] * 100, 1) if v["total"] > 0 else 0
        for subj, v in subject_acc.items()
    }

    diff_perf = await get_difficulty_performance(db, user_id, exam_type)

    return {
        "total_exams": total_exams,
        "avg_score": avg_score,
        "best_score": best_score,
        "current_streak": await _get_streak(db, user_id),
        "total_time_spent": total_time,
        "current_level": current_level,
        "predicted_score": None,
        "weak_topics": weak,
        "strong_topics": strong,
        "recent_sessions": recent_sessions,
        "score_trend": score_trend,
        "subject_accuracy": subject_accuracy,
        "difficulty_performance": diff_perf,
    }


async def get_topic_accuracy(
    db: AsyncSession,
    user_id: int,
    exam_type: Optional[str],
    subject: Optional[str]
) -> List[dict]:
    query = (
        select(
            Question.subject,
            Question.topic,
            func.count(QuestionAttempt.id).label("total"),
            func.sum(QuestionAttempt.is_correct.cast(db.dialect.colspecs.get(type(True), type(True)) if hasattr(db, 'dialect') else type(True))).label("correct"),
            func.avg(QuestionAttempt.time_spent_seconds).label("avg_time"),
        )
        .join(Question, QuestionAttempt.question_id == Question.id)
        .where(QuestionAttempt.user_id == user_id)
        .group_by(Question.subject, Question.topic)
    )
    if exam_type:
        query = query.where(Question.exam_type == exam_type)
    if subject:
        query = query.where(Question.subject == subject)

    result = await db.execute(query)
    rows = result.all()
    return [
        {
            "subject": row[0],
            "topic": row[1],
            "attempted": row[2] or 0,
            "correct": int(row[3] or 0),
            "accuracy": round((int(row[3] or 0) / row[2] * 100) if row[2] else 0, 1),
            "avg_time": round(float(row[4] or 0), 1),
        }
        for row in rows
    ]


async def get_difficulty_performance(
    db: AsyncSession,
    user_id: int,
    exam_type: Optional[str]
) -> dict:
    query = (
        select(
            Question.difficulty,
            func.count(QuestionAttempt.id).label("total"),
            func.sum(QuestionAttempt.is_correct.cast(type(True))).label("correct"),
        )
        .join(Question, QuestionAttempt.question_id == Question.id)
        .where(QuestionAttempt.user_id == user_id)
        .group_by(Question.difficulty)
    )
    if exam_type:
        query = query.where(Question.exam_type == exam_type)

    result = await db.execute(query)
    level_names = {1: "Very Easy", 2: "Easy", 3: "Moderate", 4: "Exam Level", 5: "Hard"}
    return {
        level_names.get(row[0], str(row[0])): round(
            (int(row[2] or 0) / row[1] * 100) if row[1] else 0, 1
        )
        for row in result.all()
    }


async def get_score_trend(
    db: AsyncSession,
    user_id: int,
    days: int,
    exam_type: Optional[str]
) -> List[dict]:
    cutoff = datetime.utcnow() - timedelta(days=days)
    filter_cond = [
        ExamSession.user_id == user_id,
        ExamSession.status == "completed",
        ExamSession.completed_at >= cutoff,
    ]
    if exam_type:
        filter_cond.append(ExamSession.exam_type == exam_type)

    result = await db.execute(
        select(ExamSession)
        .where(and_(*filter_cond))
        .order_by(ExamSession.completed_at.asc())
    )
    sessions = result.scalars().all()
    return [
        {
            "date": s.completed_at.strftime("%Y-%m-%d") if s.completed_at else "",
            "score": round(s.obtained_marks / s.total_marks * 100, 1) if s.total_marks else 0,
            "marks": s.obtained_marks,
        }
        for s in sessions
    ]


async def get_predicted_score(db: AsyncSession, user_id: int, exam_type: str) -> dict:
    """Simple score prediction based on recent performance."""
    stats = await get_topic_accuracy(db, user_id, exam_type, None)
    if not stats:
        return {"predicted_score": None, "confidence": 0}

    total_acc = sum(t["accuracy"] for t in stats) / len(stats)
    max_marks = 720 if exam_type == "NEET" else 100  # NEET max 720, GATE 100

    predicted = round((total_acc / 100) * max_marks, 1)
    confidence = min(sum(t["attempted"] for t in stats) / 50, 1.0)  # More attempts = more confidence

    return {
        "predicted_score": predicted,
        "max_marks": max_marks,
        "confidence": round(confidence, 2),
        "based_on_attempts": sum(t["attempted"] for t in stats),
    }


async def _get_streak(db: AsyncSession, user_id: int) -> int:
    """Calculate consecutive days of exam taking."""
    result = await db.execute(
        select(func.date(ExamSession.completed_at).label("exam_date"))
        .where(ExamSession.user_id == user_id, ExamSession.status == "completed")
        .group_by(func.date(ExamSession.completed_at))
        .order_by(func.date(ExamSession.completed_at).desc())
        .limit(30)
    )
    dates = [row[0] for row in result.all()]
    if not dates:
        return 0

    streak = 1
    today = datetime.utcnow().date()
    if dates[0] != today and dates[0] != today - timedelta(days=1):
        return 0

    for i in range(1, len(dates)):
        if (dates[i - 1] - dates[i]).days == 1:
            streak += 1
        else:
            break
    return streak
