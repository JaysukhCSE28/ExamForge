from fastapi import APIRouter, Depends, HTTPException, BackgroundTasks
from sqlalchemy.orm import Session
from pydantic import BaseModel
from typing import Optional, List
from app.db.database import get_db
from app.models.question import Question
from app.models.user import User
from app.core.dependencies import get_current_user, get_admin_user
from app.services import ai_service

router = APIRouter(prefix="/ai", tags=["AI Features"])


class ExplainRequest(BaseModel):
    question_id: int


class GenerateRequest(BaseModel):
    exam_type: str
    subject: str
    topic: str
    difficulty_level: int = 3
    count: int = 5
    question_type: str = "MCQ"


class PredictDifficultyRequest(BaseModel):
    question_id: Optional[int] = None
    question_text: Optional[str] = None
    subject: str
    topic: str
    exam_type: str


@router.post("/explain")
async def get_explanation(
    req: ExplainRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    q = db.query(Question).filter(Question.id == req.question_id).first()
    if not q:
        raise HTTPException(404, "Question not found")

    # Use cached AI explanation if available
    if q.ai_explanation:
        return {"explanation": q.ai_explanation, "cached": True}

    options = {
        "A": q.option_a, "B": q.option_b,
        "C": q.option_c, "D": q.option_d,
    }
    explanation = await ai_service.generate_explanation(
        q.question_text, q.correct_answer, q.subject, q.topic, options
    )

    # Cache it
    q.ai_explanation = explanation
    db.commit()
    return {"explanation": explanation, "cached": False}


@router.post("/generate-questions")
async def generate_questions(
    req: GenerateRequest,
    db: Session = Depends(get_db),
    admin: User = Depends(get_admin_user),
):
    questions = await ai_service.generate_questions(
        req.exam_type, req.subject, req.topic,
        req.difficulty_level, req.count, req.question_type
    )

    if not questions:
        raise HTTPException(500, "AI failed to generate questions. Check your API key.")

    # Store as unapproved questions
    saved = []
    for q_data in questions:
        q = Question(
            exam_type=req.exam_type,
            subject=req.subject,
            topic=req.topic,
            difficulty_level=req.difficulty_level,
            question_text=q_data.get("question_text", ""),
            option_a=q_data.get("option_a"),
            option_b=q_data.get("option_b"),
            option_c=q_data.get("option_c"),
            option_d=q_data.get("option_d"),
            correct_answer=q_data.get("correct_answer", ""),
            explanation=q_data.get("explanation"),
            is_ai_generated=True,
            is_approved=False,
        )
        db.add(q)
        saved.append(q)

    db.commit()
    return {"generated": len(saved), "message": "Questions saved for review"}


@router.post("/predict-difficulty")
async def predict_difficulty(req: PredictDifficultyRequest):
    if req.question_id:
        pass  # Could look up question text
    if not req.question_text:
        raise HTTPException(400, "Provide question_text or question_id")

    result = await ai_service.predict_difficulty(
        req.question_text, req.subject, req.topic, req.exam_type
    )
    return result


@router.get("/performance-analysis")
async def performance_analysis(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    from app.models.analytics import UserPerformance
    perfs = db.query(UserPerformance).filter(
        UserPerformance.user_id == current_user.id
    ).all()

    perf_data = {
        "overall_accuracy": current_user.overall_accuracy,
        "difficulty_level": current_user.current_difficulty_level,
        "topics": [
            {
                "subject": p.subject,
                "topic": p.topic,
                "accuracy": p.accuracy,
                "attempted": p.total_attempted,
            }
            for p in perfs
        ]
    }

    analysis = await ai_service.analyze_performance_ai(perf_data)
    return {"analysis": analysis}
