from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from typing import Optional, List
from datetime import datetime

from app.models import ExamSession, QuestionAttempt, Question
from app.schemas import ExamSessionCreate, ExamSessionOut, ExamSubmit, ExamResult
from app.services.question_service import get_questions_for_exam

# ─── Exam Patterns ────────────────────────────────────────────────────────────

NEET_PATTERN = {
    "total": 180,
    "duration_minutes": 200,
    "distribution": {"Physics": 45, "Chemistry": 45, "Biology": 90},
    "marks_correct": 4,
    "marks_incorrect": -1,
}

GATE_PATTERN = {
    "total": 65,
    "duration_minutes": 180,
    "distribution": {"General Aptitude": 10, "Core Subject": 55},
    "marks_correct": None,  # Variable: 1 or 2 marks
    "marks_incorrect": None,  # Variable
}


async def create_exam_session(
    db: AsyncSession,
    config: ExamSessionCreate,
    user
) -> dict:
    pattern = NEET_PATTERN if config.exam_type == "NEET" else GATE_PATTERN
    difficulty = config.difficulty_level or user.current_level
    distribution = config.custom_subjects or pattern["distribution"]

    # Fetch questions per subject
    all_questions = []
    for subject, count in distribution.items():
        questions = await get_questions_for_exam(
            db,
            exam_type=config.exam_type,
            subject=subject,
            count=count,
            difficulty_level=difficulty,
            exclude_ids=[q.id for q in all_questions]
        )
        all_questions.extend(questions)

    import random
    random.shuffle(all_questions)

    # Create session
    session = ExamSession(
        user_id=user.id,
        exam_type=config.exam_type,
        session_name=f"{config.exam_type} Mock - {datetime.utcnow().strftime('%b %d, %Y')}",
        total_questions=len(all_questions),
        duration_minutes=pattern["duration_minutes"],
        difficulty_level=difficulty,
        subject_distribution=distribution,
        status="in_progress"
    )
    db.add(session)
    await db.flush()
    await db.refresh(session)

    # Attach questions (without answers for exam interface)
    return {
        "id": session.id,
        "exam_type": session.exam_type,
        "session_name": session.session_name,
        "total_questions": session.total_questions,
        "duration_minutes": session.duration_minutes,
        "difficulty_level": session.difficulty_level,
        "subject_distribution": session.subject_distribution,
        "status": session.status,
        "started_at": session.started_at,
        "questions": [_question_to_dict(q) for q in all_questions]
    }


def _question_to_dict(q: Question) -> dict:
    return {
        "id": q.id,
        "exam_type": q.exam_type,
        "question_type": q.question_type,
        "subject": q.subject,
        "topic": q.topic,
        "difficulty": q.difficulty,
        "question_text": q.question_text,
        "question_image": q.question_image,
        "option_a": q.option_a,
        "option_b": q.option_b,
        "option_c": q.option_c,
        "option_d": q.option_d,
        "marks": q.marks,
        "negative_marks": q.negative_marks,
        "year": q.year,
        "source": q.source,
        "status": q.status,
        "is_ai_generated": q.is_ai_generated,
    }


async def submit_exam(
    db: AsyncSession,
    submission: ExamSubmit,
    user
) -> dict:
    # Get session
    result = await db.execute(
        select(ExamSession).where(
            ExamSession.id == submission.session_id,
            ExamSession.user_id == user.id
        )
    )
    session = result.scalar_one_or_none()
    if not session:
        from fastapi import HTTPException
        raise HTTPException(status_code=404, detail="Session not found")

    # Get all questions for this session
    question_ids = [a.question_id for a in submission.answers]
    q_result = await db.execute(
        select(Question).where(Question.id.in_(question_ids))
    )
    questions = {q.id: q for q in q_result.scalars().all()}

    # Calculate results
    total_marks = sum(q.marks for q in questions.values())
    obtained_marks = 0.0
    correct_count = 0
    incorrect_count = 0
    unattempted_count = 0
    subject_results = {}
    question_details = []

    for i, ans in enumerate(submission.answers):
        q = questions.get(ans.question_id)
        if not q:
            continue

        subject = q.subject
        if subject not in subject_results:
            subject_results[subject] = {
                "total": 0, "correct": 0, "incorrect": 0,
                "unattempted": 0, "marks": 0
            }
        subject_results[subject]["total"] += 1

        marks_awarded = 0.0
        is_correct = False

        if ans.given_answer is None or ans.given_answer == "":
            unattempted_count += 1
            subject_results[subject]["unattempted"] += 1
        else:
            correct = _check_answer(q, ans.given_answer)
            is_correct = correct
            if correct:
                marks_awarded = q.marks
                correct_count += 1
                subject_results[subject]["correct"] += 1
            else:
                marks_awarded = -q.negative_marks
                incorrect_count += 1
                subject_results[subject]["incorrect"] += 1

        obtained_marks += marks_awarded
        subject_results[subject]["marks"] = subject_results[subject].get("marks", 0) + marks_awarded

        # Save attempt
        attempt = QuestionAttempt(
            user_id=user.id,
            session_id=submission.session_id,
            question_id=ans.question_id,
            question_number=i + 1,
            given_answer=ans.given_answer,
            is_correct=is_correct,
            is_marked_review=ans.is_marked_review,
            marks_awarded=marks_awarded,
            time_spent_seconds=ans.time_spent_seconds,
        )
        db.add(attempt)

        question_details.append({
            "question_id": ans.question_id,
            "subject": subject,
            "topic": q.topic,
            "difficulty": q.difficulty,
            "given_answer": ans.given_answer,
            "correct_answer": q.correct_answer,
            "is_correct": is_correct,
            "marks_awarded": marks_awarded,
            "time_spent": ans.time_spent_seconds,
        })

    # Update session
    session.status = "completed"
    session.completed_at = datetime.utcnow()
    session.time_spent_seconds = submission.time_spent_seconds
    session.total_marks = total_marks
    session.obtained_marks = obtained_marks
    session.correct_count = correct_count
    session.incorrect_count = incorrect_count
    session.unattempted_count = unattempted_count
    session.subject_results = subject_results
    session.tab_switches = submission.tab_switches

    await db.flush()

    accuracy = (correct_count / len(submission.answers) * 100) if submission.answers else 0

    return {
        "session_id": submission.session_id,
        "exam_type": session.exam_type,
        "total_marks": total_marks,
        "obtained_marks": obtained_marks,
        "correct_count": correct_count,
        "incorrect_count": incorrect_count,
        "unattempted_count": unattempted_count,
        "accuracy": round(accuracy, 2),
        "time_spent_seconds": submission.time_spent_seconds,
        "subject_results": subject_results,
        "percentile_estimate": _estimate_percentile(session.exam_type, obtained_marks, total_marks),
        "rank_estimate": None,
        "question_details": question_details,
    }


def _check_answer(question: Question, given_answer: str) -> bool:
    if question.question_type == "MSQ":
        given = set(given_answer.upper().split(","))
        correct = set(question.correct_answers_msq or [])
        return given == correct
    elif question.question_type == "NAT":
        try:
            val = float(given_answer)
            nat_range = question.nat_answer_range or {}
            return nat_range.get("min", 0) <= val <= nat_range.get("max", 0)
        except ValueError:
            return False
    else:  # MCQ
        return given_answer.upper() == question.correct_answer.upper()


def _estimate_percentile(exam_type: str, obtained: float, total: float) -> float:
    """Simple percentile estimation based on score percentage."""
    if total == 0:
        return 0
    pct = (obtained / total) * 100
    # Rough NEET/GATE distribution
    if exam_type == "NEET":
        if pct >= 90: return 99.5
        elif pct >= 80: return 97.0
        elif pct >= 70: return 90.0
        elif pct >= 60: return 75.0
        elif pct >= 50: return 55.0
        elif pct >= 40: return 35.0
        else: return 15.0
    else:  # GATE
        if pct >= 85: return 99.0
        elif pct >= 70: return 95.0
        elif pct >= 60: return 85.0
        elif pct >= 50: return 70.0
        else: return 40.0


async def get_exam_session(db: AsyncSession, session_id: int, user_id: int):
    result = await db.execute(
        select(ExamSession).where(
            ExamSession.id == session_id,
            ExamSession.user_id == user_id
        )
    )
    return result.scalar_one_or_none()


async def get_user_sessions(db: AsyncSession, user_id: int, page: int, per_page: int):
    result = await db.execute(
        select(ExamSession)
        .where(ExamSession.user_id == user_id)
        .order_by(ExamSession.started_at.desc())
        .offset((page - 1) * per_page)
        .limit(per_page)
    )
    sessions = result.scalars().all()
    return [
        {
            "id": s.id,
            "exam_type": s.exam_type,
            "session_name": s.session_name,
            "status": s.status,
            "total_questions": s.total_questions,
            "correct_count": s.correct_count,
            "obtained_marks": s.obtained_marks,
            "total_marks": s.total_marks,
            "started_at": s.started_at,
            "completed_at": s.completed_at,
        }
        for s in sessions
    ]


async def get_session_result(db: AsyncSession, session_id: int, user_id: int):
    session = await get_exam_session(db, session_id, user_id)
    if not session or session.status != "completed":
        return None
    return {
        "session_id": session.id,
        "exam_type": session.exam_type,
        "total_marks": session.total_marks,
        "obtained_marks": session.obtained_marks,
        "correct_count": session.correct_count,
        "incorrect_count": session.incorrect_count,
        "unattempted_count": session.unattempted_count,
        "accuracy": round(
            (session.correct_count / session.total_questions * 100)
            if session.total_questions else 0, 2
        ),
        "time_spent_seconds": session.time_spent_seconds,
        "subject_results": session.subject_results or {},
        "percentile_estimate": None,
        "rank_estimate": None,
        "question_details": [],
    }
