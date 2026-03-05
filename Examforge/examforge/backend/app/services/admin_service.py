from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func, update
from typing import Optional, List
from datetime import datetime

from app.models import User, Question, ExamSession, ScrapedQuestion, QuestionStatus
from app.schemas import AdminUserUpdate


async def get_platform_stats(db: AsyncSession) -> dict:
    users_count = (await db.execute(select(func.count(User.id)))).scalar()
    questions_count = (await db.execute(select(func.count(Question.id)))).scalar()
    sessions_count = (await db.execute(select(func.count(ExamSession.id)))).scalar()
    pending_count = (await db.execute(
        select(func.count(Question.id)).where(Question.status == QuestionStatus.PENDING)
    )).scalar()
    scraped_count = (await db.execute(
        select(func.count(ScrapedQuestion.id)).where(ScrapedQuestion.status == "pending")
    )).scalar()

    return {
        "total_users": users_count,
        "total_questions": questions_count,
        "total_exams_taken": sessions_count,
        "pending_questions": pending_count,
        "pending_scraped": scraped_count,
    }


async def get_all_users(
    db: AsyncSession,
    page: int,
    per_page: int,
    search: Optional[str]
) -> dict:
    query = select(User)
    if search:
        query = query.where(
            (User.email.ilike(f"%{search}%")) | (User.username.ilike(f"%{search}%"))
        )
    total = (await db.execute(select(func.count()).select_from(query.subquery()))).scalar()
    users = (await db.execute(query.offset((page-1)*per_page).limit(per_page))).scalars().all()
    return {
        "items": [
            {
                "id": u.id, "email": u.email, "username": u.username,
                "full_name": u.full_name, "is_active": u.is_active,
                "is_admin": u.is_admin, "target_exam": u.target_exam,
                "current_level": u.current_level, "created_at": u.created_at
            }
            for u in users
        ],
        "total": total, "page": page, "per_page": per_page
    }


async def update_user_admin(db: AsyncSession, user_id: int, updates: AdminUserUpdate):
    result = await db.execute(select(User).where(User.id == user_id))
    user = result.scalar_one_or_none()
    if not user:
        from fastapi import HTTPException
        raise HTTPException(status_code=404, detail="User not found")
    for field, value in updates.model_dump(exclude_none=True).items():
        setattr(user, field, value)
    await db.flush()
    return {"success": True}


async def get_all_questions_admin(
    db: AsyncSession,
    status: Optional[str],
    exam_type: Optional[str],
    page: int,
    per_page: int
) -> dict:
    query = select(Question)
    if status:
        query = query.where(Question.status == status)
    if exam_type:
        query = query.where(Question.exam_type == exam_type)
    total = (await db.execute(select(func.count()).select_from(query.subquery()))).scalar()
    questions = (await db.execute(
        query.order_by(Question.created_at.desc())
        .offset((page-1)*per_page).limit(per_page)
    )).scalars().all()
    return {"items": questions, "total": total, "page": page, "per_page": per_page}


async def bulk_approve_questions(
    db: AsyncSession,
    question_ids: List[int],
    action: str,
    admin_id: int
) -> dict:
    new_status = QuestionStatus.APPROVED if action == "approve" else QuestionStatus.REJECTED
    await db.execute(
        update(Question)
        .where(Question.id.in_(question_ids))
        .values(status=new_status)
    )
    return {"updated": len(question_ids), "action": action}


async def get_scraped_questions(
    db: AsyncSession, status: str, page: int, per_page: int
) -> dict:
    query = select(ScrapedQuestion).where(ScrapedQuestion.status == status)
    total = (await db.execute(select(func.count()).select_from(query.subquery()))).scalar()
    items = (await db.execute(
        query.order_by(ScrapedQuestion.scraped_at.desc())
        .offset((page-1)*per_page).limit(per_page)
    )).scalars().all()
    return {"items": items, "total": total}


async def approve_scraped_question(
    db: AsyncSession,
    scraped_id: int,
    question_data: dict,
    admin_id: int
) -> dict:
    result = await db.execute(select(ScrapedQuestion).where(ScrapedQuestion.id == scraped_id))
    scraped = result.scalar_one_or_none()
    if not scraped:
        from fastapi import HTTPException
        raise HTTPException(status_code=404)

    # Create approved question
    from app.schemas import QuestionCreate
    q_data = QuestionCreate(**question_data)
    from app.services.question_service import create_question
    q = await create_question(db, q_data, admin_id)

    # Mark question as approved
    from app.models import QuestionStatus
    from sqlalchemy import update as sql_update
    await db.execute(
        sql_update(Question).where(Question.id == q.id).values(status=QuestionStatus.APPROVED)
    )

    scraped.status = "approved"
    scraped.question_id = q.id
    scraped.reviewed_at = datetime.utcnow()
    scraped.reviewed_by = admin_id
    await db.flush()
    return {"success": True, "question_id": q.id}
