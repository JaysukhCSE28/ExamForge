from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import List, Optional
from app.db.database import get_db
from app.models.question import Question, ExamType
from app.schemas.question import QuestionCreate, QuestionResponse, QuestionPublic, QuestionFilter
from app.core.dependencies import get_current_user, get_admin_user
from app.models.user import User

router = APIRouter(prefix="/questions", tags=["Questions"])


@router.get("/", response_model=List[QuestionResponse])
def list_questions(
    exam_type: Optional[str] = None,
    subject: Optional[str] = None,
    topic: Optional[str] = None,
    difficulty_level: Optional[int] = None,
    is_approved: Optional[bool] = True,
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_admin_user),
):
    q = db.query(Question)
    if exam_type:
        q = q.filter(Question.exam_type == exam_type)
    if subject:
        q = q.filter(Question.subject.ilike(f"%{subject}%"))
    if topic:
        q = q.filter(Question.topic.ilike(f"%{topic}%"))
    if difficulty_level:
        q = q.filter(Question.difficulty_level == difficulty_level)
    if is_approved is not None:
        q = q.filter(Question.is_approved == is_approved)

    total = q.count()
    questions = q.offset((page - 1) * page_size).limit(page_size).all()
    return questions


@router.post("/", response_model=QuestionResponse, status_code=201)
def create_question(
    data: QuestionCreate,
    db: Session = Depends(get_db),
    admin: User = Depends(get_admin_user),
):
    question = Question(**data.model_dump())
    question.is_approved = True
    db.add(question)
    db.commit()
    db.refresh(question)
    return question


@router.get("/{question_id}", response_model=QuestionResponse)
def get_question(
    question_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    q = db.query(Question).filter(Question.id == question_id).first()
    if not q:
        raise HTTPException(404, "Question not found")
    return q


@router.put("/{question_id}", response_model=QuestionResponse)
def update_question(
    question_id: int,
    data: QuestionCreate,
    db: Session = Depends(get_db),
    admin: User = Depends(get_admin_user),
):
    q = db.query(Question).filter(Question.id == question_id).first()
    if not q:
        raise HTTPException(404, "Question not found")
    for field, value in data.model_dump(exclude_none=True).items():
        setattr(q, field, value)
    db.commit()
    db.refresh(q)
    return q


@router.delete("/{question_id}", status_code=204)
def delete_question(
    question_id: int,
    db: Session = Depends(get_db),
    admin: User = Depends(get_admin_user),
):
    q = db.query(Question).filter(Question.id == question_id).first()
    if not q:
        raise HTTPException(404, "Question not found")
    db.delete(q)
    db.commit()


@router.patch("/{question_id}/approve")
def approve_question(
    question_id: int,
    db: Session = Depends(get_db),
    admin: User = Depends(get_admin_user),
):
    q = db.query(Question).filter(Question.id == question_id).first()
    if not q:
        raise HTTPException(404, "Question not found")
    q.is_approved = True
    db.commit()
    return {"message": "Question approved"}


@router.get("/subjects/{exam_type}")
def get_subjects(exam_type: str, db: Session = Depends(get_db)):
    subjects = (
        db.query(Question.subject)
        .filter(Question.exam_type == exam_type, Question.is_approved == True)
        .distinct()
        .all()
    )
    return [s[0] for s in subjects]


@router.get("/topics/{exam_type}/{subject}")
def get_topics(exam_type: str, subject: str, db: Session = Depends(get_db)):
    topics = (
        db.query(Question.topic)
        .filter(
            Question.exam_type == exam_type,
            Question.subject == subject,
            Question.is_approved == True,
        )
        .distinct()
        .all()
    )
    return [t[0] for t in topics]
