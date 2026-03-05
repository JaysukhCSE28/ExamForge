from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.ext.asyncio import AsyncSession
from typing import Optional, List

from app.db.session import get_db
from app.schemas import QuestionCreate, QuestionUpdate, QuestionOut, QuestionWithAnswer
from app.services.question_service import (
    create_question, get_question, get_questions,
    update_question, delete_question, bulk_update_status
)
from app.core.security import get_current_user, get_current_admin

router = APIRouter(prefix="/questions", tags=["Questions"])


@router.get("/", response_model=dict)
async def list_questions(
    exam_type: Optional[str] = None,
    subject: Optional[str] = None,
    topic: Optional[str] = None,
    difficulty: Optional[int] = Query(None, ge=1, le=5),
    question_type: Optional[str] = None,
    status: Optional[str] = "approved",
    page: int = Query(1, ge=1),
    per_page: int = Query(20, ge=1, le=100),
    db: AsyncSession = Depends(get_db),
    current_user=Depends(get_current_user)
):
    questions, total = await get_questions(
        db, exam_type=exam_type, subject=subject, topic=topic,
        difficulty=difficulty, question_type=question_type,
        status=status, page=page, per_page=per_page
    )
    return {
        "items": [QuestionOut.model_validate(q) for q in questions],
        "total": total,
        "page": page,
        "per_page": per_page,
        "pages": (total + per_page - 1) // per_page
    }


@router.get("/{question_id}", response_model=QuestionWithAnswer)
async def get_question_detail(
    question_id: int,
    db: AsyncSession = Depends(get_db),
    current_user=Depends(get_current_user)
):
    q = await get_question(db, question_id)
    if not q:
        raise HTTPException(status_code=404, detail="Question not found")
    return q


@router.post("/", response_model=QuestionOut, status_code=201)
async def create_new_question(
    question_data: QuestionCreate,
    db: AsyncSession = Depends(get_db),
    current_user=Depends(get_current_admin)
):
    return await create_question(db, question_data, current_user.id)


@router.put("/{question_id}", response_model=QuestionOut)
async def update_existing_question(
    question_id: int,
    updates: QuestionUpdate,
    db: AsyncSession = Depends(get_db),
    current_user=Depends(get_current_admin)
):
    q = await update_question(db, question_id, updates)
    if not q:
        raise HTTPException(status_code=404, detail="Question not found")
    return q


@router.delete("/{question_id}", status_code=204)
async def delete_existing_question(
    question_id: int,
    db: AsyncSession = Depends(get_db),
    current_user=Depends(get_current_admin)
):
    success = await delete_question(db, question_id)
    if not success:
        raise HTTPException(status_code=404, detail="Question not found")


@router.get("/subjects/{exam_type}", response_model=List[dict])
async def get_subjects(
    exam_type: str,
    db: AsyncSession = Depends(get_db),
    current_user=Depends(get_current_user)
):
    from app.services.question_service import get_subjects_for_exam
    return await get_subjects_for_exam(db, exam_type)
