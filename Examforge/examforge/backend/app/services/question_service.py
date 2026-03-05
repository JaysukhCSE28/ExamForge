from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func, distinct
from sqlalchemy.orm import selectinload
from typing import Optional, Tuple, List

from app.models import Question, QuestionStatus
from app.schemas import QuestionCreate, QuestionUpdate


async def create_question(
    db: AsyncSession,
    data: QuestionCreate,
    created_by: int,
    is_ai: bool = False
) -> Question:
    question = Question(
        **data.model_dump(),
        created_by=created_by,
        is_ai_generated=is_ai,
        status=QuestionStatus.PENDING if not is_ai else QuestionStatus.PENDING
    )
    db.add(question)
    await db.flush()
    await db.refresh(question)
    return question


async def get_question(db: AsyncSession, question_id: int) -> Optional[Question]:
    result = await db.execute(
        select(Question).where(Question.id == question_id)
    )
    return result.scalar_one_or_none()


async def get_questions(
    db: AsyncSession,
    exam_type: Optional[str] = None,
    subject: Optional[str] = None,
    topic: Optional[str] = None,
    difficulty: Optional[int] = None,
    question_type: Optional[str] = None,
    status: Optional[str] = "approved",
    page: int = 1,
    per_page: int = 20
) -> Tuple[List[Question], int]:
    query = select(Question)
    if exam_type:
        query = query.where(Question.exam_type == exam_type)
    if subject:
        query = query.where(Question.subject == subject)
    if topic:
        query = query.where(Question.topic == topic)
    if difficulty:
        query = query.where(Question.difficulty == difficulty)
    if question_type:
        query = query.where(Question.question_type == question_type)
    if status:
        query = query.where(Question.status == status)

    # Count
    count_query = select(func.count()).select_from(query.subquery())
    total = (await db.execute(count_query)).scalar()

    # Paginate
    query = query.offset((page - 1) * per_page).limit(per_page)
    questions = (await db.execute(query)).scalars().all()
    return list(questions), total


async def get_questions_for_exam(
    db: AsyncSession,
    exam_type: str,
    subject: str,
    count: int,
    difficulty_level: int,
    exclude_ids: List[int] = []
) -> List[Question]:
    """Fetch questions for exam generation with adaptive difficulty."""
    # Difficulty range based on adaptive level
    diff_ranges = {
        1: [1, 2],
        2: [1, 2, 3],
        3: [2, 3, 4],
        4: [3, 4, 5],
        5: [4, 5]
    }
    allowed_diffs = diff_ranges.get(difficulty_level, [1, 2, 3, 4, 5])

    query = (
        select(Question)
        .where(Question.exam_type == exam_type)
        .where(Question.subject == subject)
        .where(Question.status == QuestionStatus.APPROVED)
        .where(Question.difficulty.in_(allowed_diffs))
    )
    if exclude_ids:
        query = query.where(Question.id.not_in(exclude_ids))

    # Random selection
    query = query.order_by(func.random()).limit(count)
    result = await db.execute(query)
    questions = result.scalars().all()
    return list(questions)


async def update_question(
    db: AsyncSession,
    question_id: int,
    updates: QuestionUpdate
) -> Optional[Question]:
    q = await get_question(db, question_id)
    if not q:
        return None
    for field, value in updates.model_dump(exclude_none=True).items():
        setattr(q, field, value)
    await db.flush()
    await db.refresh(q)
    return q


async def delete_question(db: AsyncSession, question_id: int) -> bool:
    q = await get_question(db, question_id)
    if not q:
        return False
    await db.delete(q)
    return True


async def get_subjects_for_exam(db: AsyncSession, exam_type: str) -> List[dict]:
    result = await db.execute(
        select(Question.subject, func.count(Question.id).label("count"))
        .where(Question.exam_type == exam_type)
        .where(Question.status == QuestionStatus.APPROVED)
        .group_by(Question.subject)
    )
    return [{"subject": row[0], "count": row[1]} for row in result.all()]
