from fastapi import APIRouter, Depends, HTTPException, BackgroundTasks
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import get_db
from app.schemas import ExamSessionCreate, ExamSessionOut, ExamSubmit, ExamResult
from app.services.exam_service import (
    create_exam_session, get_exam_session,
    submit_exam, get_user_sessions
)
from app.core.security import get_current_user

router = APIRouter(prefix="/exam", tags=["Exam"])


@router.post("/start", response_model=ExamSessionOut, status_code=201)
async def start_exam(
    config: ExamSessionCreate,
    db: AsyncSession = Depends(get_db),
    current_user=Depends(get_current_user)
):
    """Start a new exam session with adaptive question selection."""
    session = await create_exam_session(db, config, current_user)
    return session


@router.get("/session/{session_id}", response_model=ExamSessionOut)
async def get_session(
    session_id: int,
    db: AsyncSession = Depends(get_db),
    current_user=Depends(get_current_user)
):
    session = await get_exam_session(db, session_id, current_user.id)
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")
    return session


@router.post("/submit", response_model=ExamResult)
async def submit_exam_session(
    submission: ExamSubmit,
    background_tasks: BackgroundTasks,
    db: AsyncSession = Depends(get_db),
    current_user=Depends(get_current_user)
):
    """Submit exam, calculate results, and update performance stats."""
    result = await submit_exam(db, submission, current_user)
    # Update performance stats and adaptive level in background
    background_tasks.add_task(
        update_user_stats_background, db, current_user.id, result
    )
    return result


@router.get("/history", response_model=list)
async def exam_history(
    page: int = 1,
    per_page: int = 10,
    db: AsyncSession = Depends(get_db),
    current_user=Depends(get_current_user)
):
    return await get_user_sessions(db, current_user.id, page, per_page)


@router.get("/result/{session_id}", response_model=ExamResult)
async def get_result(
    session_id: int,
    db: AsyncSession = Depends(get_db),
    current_user=Depends(get_current_user)
):
    from app.services.exam_service import get_session_result
    result = await get_session_result(db, session_id, current_user.id)
    if not result:
        raise HTTPException(status_code=404, detail="Result not found")
    return result


async def update_user_stats_background(db, user_id: int, result: ExamResult):
    """Background task to update adaptive difficulty and performance stats."""
    from app.services.adaptive_service import update_adaptive_level
    await update_adaptive_level(db, user_id, result)
