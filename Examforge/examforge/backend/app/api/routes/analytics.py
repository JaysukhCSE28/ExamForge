from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from sqlalchemy import func
from typing import List, Dict
from app.db.database import get_db
from app.models.user import User
from app.models.analytics import UserPerformance
from app.models.exam import ExamSession, ExamStatus
from app.core.dependencies import get_current_user
from app.services.adaptive import get_weak_topics, predict_exam_score

router = APIRouter(prefix="/analytics", tags=["Analytics"])


@router.get("/dashboard")
def get_dashboard(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    exam_type = current_user.target_exam

    # Overall stats
    total_sessions = db.query(ExamSession).filter(
        ExamSession.user_id == current_user.id,
        ExamSession.status == ExamStatus.COMPLETED,
    ).count()

    completed_sessions = db.query(ExamSession).filter(
        ExamSession.user_id == current_user.id,
        ExamSession.status == ExamStatus.COMPLETED,
    ).order_by(ExamSession.submitted_at.desc()).limit(10).all()

    # Score trend
    score_trend = [
        {
            "date": s.submitted_at.strftime("%b %d") if s.submitted_at else "",
            "score": s.score or 0,
            "max_score": s.max_score or 1,
            "percentage": round((s.score or 0) / (s.max_score or 1) * 100, 1),
        }
        for s in reversed(completed_sessions)
    ]

    # Topic performance
    topic_performances = db.query(UserPerformance).filter(
        UserPerformance.user_id == current_user.id,
        UserPerformance.exam_type == exam_type,
    ).all()

    topic_data = [
        {
            "subject": p.subject,
            "topic": p.topic,
            "accuracy": round(p.accuracy * 100, 1),
            "total_attempted": p.total_attempted,
            "total_correct": p.total_correct,
        }
        for p in topic_performances
    ]

    # Weak topics
    weak_topics = get_weak_topics(db, current_user.id, exam_type, 5)
    weak_data = [
        {
            "subject": p.subject,
            "topic": p.topic,
            "accuracy": round(p.accuracy * 100, 1),
            "attempted": p.total_attempted,
        }
        for p in weak_topics
    ]

    # Predicted score
    prediction = predict_exam_score(db, current_user.id, exam_type)

    # Difficulty performance
    difficulty_perf = {}
    for p in topic_performances:
        if p.difficulty_breakdown:
            for diff, stats in p.difficulty_breakdown.items():
                if diff not in difficulty_perf:
                    difficulty_perf[diff] = {"correct": 0, "total": 0}
                difficulty_perf[diff]["correct"] += stats.get("correct", 0)
                difficulty_perf[diff]["total"] += stats.get("total", 0)

    diff_chart = [
        {
            "level": int(k),
            "label": ["", "Very Easy", "Easy", "Moderate", "Exam Level", "Hard"][int(k)],
            "accuracy": round(v["correct"] / v["total"] * 100, 1) if v["total"] > 0 else 0,
            "attempted": v["total"],
        }
        for k, v in sorted(difficulty_perf.items())
    ]

    return {
        "overall": {
            "total_exams": total_sessions,
            "total_questions": current_user.total_questions_attempted or 0,
            "overall_accuracy": round((current_user.overall_accuracy or 0) * 100, 2),
            "difficulty_level": current_user.current_difficulty_level,
        },
        "score_trend": score_trend,
        "topic_performance": topic_data,
        "weak_topics": weak_data,
        "difficulty_chart": diff_chart,
        "prediction": prediction,
    }


@router.get("/subject/{subject}")
def subject_analytics(
    subject: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    perfs = db.query(UserPerformance).filter(
        UserPerformance.user_id == current_user.id,
        UserPerformance.subject == subject,
    ).all()

    return [
        {
            "topic": p.topic,
            "accuracy": round(p.accuracy * 100, 1),
            "total_attempted": p.total_attempted,
            "avg_time": round(p.avg_time_seconds, 1),
        }
        for p in perfs
    ]
