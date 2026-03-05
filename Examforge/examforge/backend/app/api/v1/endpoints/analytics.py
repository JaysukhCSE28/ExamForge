from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession
from typing import Optional

from app.db.session import get_db
from app.schemas import DashboardStats
from app.services.analytics_service import (
    get_dashboard_stats, get_topic_accuracy,
    get_difficulty_performance, get_score_trend,
    get_predicted_score
)
from app.core.security import get_current_user

router = APIRouter(prefix="/analytics", tags=["Analytics"])


@router.get("/dashboard", response_model=DashboardStats)
async def dashboard(
    exam_type: Optional[str] = None,
    db: AsyncSession = Depends(get_db),
    current_user=Depends(get_current_user)
):
    return await get_dashboard_stats(db, current_user.id, exam_type)


@router.get("/topic-accuracy")
async def topic_accuracy(
    exam_type: Optional[str] = None,
    subject: Optional[str] = None,
    db: AsyncSession = Depends(get_db),
    current_user=Depends(get_current_user)
):
    return await get_topic_accuracy(db, current_user.id, exam_type, subject)


@router.get("/difficulty-performance")
async def difficulty_performance(
    exam_type: Optional[str] = None,
    db: AsyncSession = Depends(get_db),
    current_user=Depends(get_current_user)
):
    return await get_difficulty_performance(db, current_user.id, exam_type)


@router.get("/score-trend")
async def score_trend(
    days: int = Query(30, ge=7, le=365),
    exam_type: Optional[str] = None,
    db: AsyncSession = Depends(get_db),
    current_user=Depends(get_current_user)
):
    return await get_score_trend(db, current_user.id, days, exam_type)


@router.get("/predicted-score")
async def predicted_score(
    exam_type: Optional[str] = None,
    db: AsyncSession = Depends(get_db),
    current_user=Depends(get_current_user)
):
    return await get_predicted_score(db, current_user.id, exam_type or current_user.target_exam)


@router.get("/weak-topics")
async def weak_topics(
    exam_type: Optional[str] = None,
    limit: int = Query(10, ge=1, le=50),
    db: AsyncSession = Depends(get_db),
    current_user=Depends(get_current_user)
):
    stats = await get_topic_accuracy(db, current_user.id, exam_type, None)
    # Sort by accuracy ascending to get weakest
    sorted_stats = sorted(stats, key=lambda x: x["accuracy"])
    return sorted_stats[:limit]
