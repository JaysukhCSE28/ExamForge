from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import get_db
from app.schemas import (
    AIExplanationRequest, AIExplanationResponse,
    AIGenerateQuestionsRequest, AIPredictDifficultyRequest
)
from app.ai.ai_service import (
    generate_explanation, generate_questions_ai,
    predict_difficulty, generate_study_plan
)
from app.core.security import get_current_user, get_current_admin

router = APIRouter(prefix="/ai", tags=["AI Features"])


@router.post("/explain", response_model=AIExplanationResponse)
async def explain_question(
    request: AIExplanationRequest,
    db: AsyncSession = Depends(get_db),
    current_user=Depends(get_current_user)
):
    """Generate AI explanation for a question."""
    from app.services.question_service import get_question
    question = await get_question(db, request.question_id)
    if not question:
        raise HTTPException(status_code=404, detail="Question not found")
    return await generate_explanation(question, request.user_answer)


@router.post("/generate-questions")
async def generate_questions(
    request: AIGenerateQuestionsRequest,
    db: AsyncSession = Depends(get_db),
    current_user=Depends(get_current_admin)
):
    """Generate new questions using AI (admin only)."""
    questions = await generate_questions_ai(request)
    # Save to DB as pending
    from app.services.question_service import create_question, QuestionCreate
    created = []
    for q_data in questions:
        q = await create_question(db, q_data, current_user.id, is_ai=True)
        created.append(q)
    return {"generated": len(created), "questions": created}


@router.post("/predict-difficulty")
async def predict_question_difficulty(
    request: AIPredictDifficultyRequest,
    current_user=Depends(get_current_admin)
):
    """Predict difficulty level of a question using AI."""
    return await predict_difficulty(request)


@router.get("/study-plan")
async def get_study_plan(
    db: AsyncSession = Depends(get_db),
    current_user=Depends(get_current_user)
):
    """Generate personalized study plan based on performance."""
    from app.services.analytics_service import get_dashboard_stats
    stats = await get_dashboard_stats(db, current_user.id, current_user.target_exam)
    return await generate_study_plan(current_user, stats)
