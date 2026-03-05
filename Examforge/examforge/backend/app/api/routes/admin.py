from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List, Dict
from app.db.database import get_db
from app.models.user import User
from app.models.question import Question
from app.models.exam import ExamSession
from app.schemas.user import UserResponse
from app.core.dependencies import get_admin_user

router = APIRouter(prefix="/admin", tags=["Admin"])


@router.get("/stats")
def admin_stats(
    db: Session = Depends(get_db),
    admin: User = Depends(get_admin_user),
):
    return {
        "total_users": db.query(User).count(),
        "active_users": db.query(User).filter(User.is_active == True).count(),
        "total_questions": db.query(Question).count(),
        "approved_questions": db.query(Question).filter(Question.is_approved == True).count(),
        "pending_questions": db.query(Question).filter(Question.is_approved == False).count(),
        "ai_generated_questions": db.query(Question).filter(Question.is_ai_generated == True).count(),
        "total_exams": db.query(ExamSession).count(),
    }


@router.get("/users", response_model=List[UserResponse])
def list_users(
    db: Session = Depends(get_db),
    admin: User = Depends(get_admin_user),
):
    return db.query(User).order_by(User.created_at.desc()).all()


@router.patch("/users/{user_id}/toggle-active")
def toggle_user(
    user_id: int,
    db: Session = Depends(get_db),
    admin: User = Depends(get_admin_user),
):
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(404, "User not found")
    user.is_active = not user.is_active
    db.commit()
    return {"user_id": user_id, "is_active": user.is_active}


@router.get("/pending-questions", response_model=List[Dict])
def pending_questions(
    db: Session = Depends(get_db),
    admin: User = Depends(get_admin_user),
):
    questions = db.query(Question).filter(Question.is_approved == False).all()
    return [
        {
            "id": q.id,
            "exam_type": q.exam_type,
            "subject": q.subject,
            "topic": q.topic,
            "question_text": q.question_text[:150] + "...",
            "is_ai_generated": q.is_ai_generated,
            "source": q.source,
        }
        for q in questions
    ]


@router.post("/bulk-approve")
def bulk_approve(
    question_ids: List[int],
    db: Session = Depends(get_db),
    admin: User = Depends(get_admin_user),
):
    updated = db.query(Question).filter(Question.id.in_(question_ids)).all()
    for q in updated:
        q.is_approved = True
    db.commit()
    return {"approved": len(updated)}


@router.post("/import-scraped")
def import_scraped_questions(
    questions: List[Dict],
    db: Session = Depends(get_db),
    admin: User = Depends(get_admin_user),
):
    """Import questions from scraper output JSON."""
    saved = 0
    for q_data in questions:
        q = Question(
            exam_type=q_data.get("exam_type", "NEET"),
            subject=q_data.get("subject", "Unknown"),
            topic=q_data.get("topic", "General"),
            question_text=q_data.get("question_text", ""),
            option_a=q_data.get("option_a"),
            option_b=q_data.get("option_b"),
            option_c=q_data.get("option_c"),
            option_d=q_data.get("option_d"),
            correct_answer=q_data.get("correct_answer", ""),
            explanation=q_data.get("explanation"),
            difficulty_level=q_data.get("difficulty_level", 3),
            marks=q_data.get("marks", 4),
            negative_marks=q_data.get("negative_marks", 1),
            source=q_data.get("source"),
            is_approved=False,
        )
        db.add(q)
        saved += 1
    db.commit()
    return {"imported": saved, "message": "Questions imported, pending approval"}
