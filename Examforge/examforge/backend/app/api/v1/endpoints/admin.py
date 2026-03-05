from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession
from typing import Optional

from app.db.session import get_db
from app.schemas import AdminUserUpdate, BulkQuestionApprove
from app.services.admin_service import (
    get_all_users, update_user_admin, get_all_questions_admin,
    bulk_approve_questions, get_scraped_questions,
    approve_scraped_question, get_platform_stats
)
from app.core.security import get_current_admin

router = APIRouter(prefix="/admin", tags=["Admin"])


@router.get("/stats")
async def platform_stats(
    db: AsyncSession = Depends(get_db),
    current_user=Depends(get_current_admin)
):
    return await get_platform_stats(db)


# ─── User Management ──────────────────────────────────────────────────────────

@router.get("/users")
async def list_users(
    page: int = Query(1, ge=1),
    per_page: int = Query(20, ge=1, le=100),
    search: Optional[str] = None,
    db: AsyncSession = Depends(get_db),
    current_user=Depends(get_current_admin)
):
    return await get_all_users(db, page, per_page, search)


@router.put("/users/{user_id}")
async def update_user(
    user_id: int,
    updates: AdminUserUpdate,
    db: AsyncSession = Depends(get_db),
    current_user=Depends(get_current_admin)
):
    return await update_user_admin(db, user_id, updates)


# ─── Question Management ──────────────────────────────────────────────────────

@router.get("/questions")
async def list_all_questions(
    status: Optional[str] = None,
    exam_type: Optional[str] = None,
    page: int = Query(1, ge=1),
    per_page: int = Query(20, ge=1, le=100),
    db: AsyncSession = Depends(get_db),
    current_user=Depends(get_current_admin)
):
    return await get_all_questions_admin(db, status, exam_type, page, per_page)


@router.post("/questions/bulk-approve")
async def bulk_approve(
    data: BulkQuestionApprove,
    db: AsyncSession = Depends(get_db),
    current_user=Depends(get_current_admin)
):
    return await bulk_approve_questions(db, data.question_ids, data.action, current_user.id)


# ─── Scraped Questions ────────────────────────────────────────────────────────

@router.get("/scraped")
async def list_scraped(
    status: str = "pending",
    page: int = 1,
    per_page: int = 20,
    db: AsyncSession = Depends(get_db),
    current_user=Depends(get_current_admin)
):
    return await get_scraped_questions(db, status, page, per_page)


@router.post("/scraped/{scraped_id}/approve")
async def approve_scraped(
    scraped_id: int,
    question_data: dict,
    db: AsyncSession = Depends(get_db),
    current_user=Depends(get_current_admin)
):
    return await approve_scraped_question(db, scraped_id, question_data, current_user.id)
