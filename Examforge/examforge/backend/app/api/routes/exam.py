from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List, Dict
from datetime import datetime
from app.db.database import get_db
from app.models.user import User
from app.models.question import Question
from app.models.exam import ExamSession, QuestionResponse, ExamStatus
from app.schemas.exam import (
    StartExamRequest, SubmitAnswerRequest, FlagQuestionRequest,
    SubmitExamRequest, ExamResultResponse, ExamSessionResponse
)
from app.schemas.question import QuestionPublic
from app.core.dependencies import get_current_user
from app.services.exam_generator import (
    generate_neet_exam, generate_gate_exam,
    calculate_neet_score, calculate_gate_score,
    NEET_PATTERN, GATE_PATTERN
)
from app.services.adaptive import update_user_difficulty, update_topic_performance

router = APIRouter(prefix="/exam", tags=["Exam"])


@router.post("/start", response_model=ExamSessionResponse)
def start_exam(
    data: StartExamRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    exam_type = data.exam_type.upper()

    # Check for existing in-progress exam
    existing = db.query(ExamSession).filter(
        ExamSession.user_id == current_user.id,
        ExamSession.status == ExamStatus.IN_PROGRESS,
    ).first()
    if existing:
        raise HTTPException(400, "You have an exam in progress. Please complete or abandon it first.")

    # Generate questions
    if exam_type == "NEET":
        questions = generate_neet_exam(db, current_user)
        duration = NEET_PATTERN["duration_minutes"] * 60
    elif exam_type == "GATE":
        questions = generate_gate_exam(db, current_user)
        duration = GATE_PATTERN["duration_minutes"] * 60
    else:
        raise HTTPException(400, "Invalid exam type. Must be NEET or GATE")

    if not questions:
        raise HTTPException(404, "Not enough questions in database. Please add more questions.")

    session = ExamSession(
        user_id=current_user.id,
        exam_type=exam_type,
        question_ids=[q.id for q in questions],
        answers={},
        flagged_questions=[],
        time_per_question={},
        total_questions=len(questions),
        duration_seconds=duration,
        time_remaining_seconds=duration,
    )
    db.add(session)
    db.commit()
    db.refresh(session)
    return session


@router.get("/{session_id}/questions", response_model=List[QuestionPublic])
def get_exam_questions(
    session_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    session = db.query(ExamSession).filter(
        ExamSession.id == session_id,
        ExamSession.user_id == current_user.id,
    ).first()
    if not session:
        raise HTTPException(404, "Exam session not found")
    if session.status != ExamStatus.IN_PROGRESS:
        raise HTTPException(400, "Exam is not in progress")

    questions = db.query(Question).filter(Question.id.in_(session.question_ids)).all()
    # Sort by original order
    q_map = {q.id: q for q in questions}
    return [q_map[qid] for qid in session.question_ids if qid in q_map]


@router.post("/{session_id}/answer")
def save_answer(
    session_id: int,
    data: SubmitAnswerRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    session = db.query(ExamSession).filter(
        ExamSession.id == session_id,
        ExamSession.user_id == current_user.id,
        ExamSession.status == ExamStatus.IN_PROGRESS,
    ).first()
    if not session:
        raise HTTPException(404, "Active exam session not found")

    answers = dict(session.answers or {})
    answers[str(data.question_id)] = data.answer
    session.answers = answers

    time_per_q = dict(session.time_per_question or {})
    time_per_q[str(data.question_id)] = data.time_spent_seconds
    session.time_per_question = time_per_q

    db.commit()
    return {"status": "saved", "question_id": data.question_id}


@router.post("/{session_id}/flag")
def flag_question(
    session_id: int,
    data: FlagQuestionRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    session = db.query(ExamSession).filter(
        ExamSession.id == session_id,
        ExamSession.user_id == current_user.id,
    ).first()
    if not session:
        raise HTTPException(404, "Exam session not found")

    flagged = list(session.flagged_questions or [])
    if data.flagged and data.question_id not in flagged:
        flagged.append(data.question_id)
    elif not data.flagged and data.question_id in flagged:
        flagged.remove(data.question_id)
    session.flagged_questions = flagged
    db.commit()
    return {"flagged": flagged}


@router.post("/{session_id}/violation")
def report_violation(
    session_id: int,
    violation_type: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Track tab switches and fullscreen exits."""
    session = db.query(ExamSession).filter(
        ExamSession.id == session_id,
        ExamSession.user_id == current_user.id,
    ).first()
    if not session:
        raise HTTPException(404, "Exam session not found")

    if violation_type == "tab_switch":
        session.tab_switch_count = (session.tab_switch_count or 0) + 1
    elif violation_type == "fullscreen_exit":
        session.fullscreen_exit_count = (session.fullscreen_exit_count or 0) + 1
    db.commit()
    return {"tab_switches": session.tab_switch_count}


@router.post("/{session_id}/submit", response_model=ExamResultResponse)
def submit_exam(
    session_id: int,
    data: SubmitExamRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    session = db.query(ExamSession).filter(
        ExamSession.id == session_id,
        ExamSession.user_id == current_user.id,
        ExamSession.status == ExamStatus.IN_PROGRESS,
    ).first()
    if not session:
        raise HTTPException(404, "Active exam session not found")

    # Load all questions
    questions = db.query(Question).filter(Question.id.in_(session.question_ids)).all()
    q_map = {q.id: q for q in questions}

    # Build response data for scoring
    responses_data = {}
    for q_id_str, answer in (session.answers or {}).items():
        q_id = int(q_id_str)
        if q_id not in q_map:
            continue
        q = q_map[q_id]
        is_correct = answer.strip().upper() == q.correct_answer.strip().upper()
        responses_data[q_id] = {
            "answer": answer,
            "is_correct": is_correct,
            "subject": q.subject,
            "topic": q.topic,
            "marks": q.marks,
            "negative_marks": q.negative_marks,
            "question_type": q.question_type,
        }

        # Update question stats
        q.times_attempted = (q.times_attempted or 0) + 1
        if is_correct:
            q.times_correct = (q.times_correct or 0) + 1

    # Score calculation
    if session.exam_type == "NEET":
        result = calculate_neet_score(responses_data)
    else:
        result = calculate_gate_score(responses_data)

    # Update session
    session.status = ExamStatus.COMPLETED
    session.submitted_at = datetime.utcnow()
    session.time_remaining_seconds = data.time_remaining_seconds
    session.score = result["score"]
    session.max_score = result["max_score"]
    session.correct_count = result["correct"]
    session.wrong_count = result["wrong"]
    session.unattempted_count = result["unattempted"]
    session.negative_marks_total = result["negative_marks"]
    session.section_analysis = result["section_analysis"]

    # Update user stats
    current_user.total_questions_attempted = (current_user.total_questions_attempted or 0) + len(responses_data)
    current_user.total_correct = (current_user.total_correct or 0) + result["correct"]

    db.commit()

    # Trigger adaptive difficulty update
    update_user_difficulty(db, current_user.id, session.exam_type)

    time_taken = session.duration_seconds - data.time_remaining_seconds
    percentage = (result["score"] / result["max_score"] * 100) if result["max_score"] > 0 else 0

    return ExamResultResponse(
        session_id=session_id,
        exam_type=session.exam_type,
        score=result["score"],
        max_score=result["max_score"],
        percentage=round(percentage, 2),
        correct_count=result["correct"],
        wrong_count=result["wrong"],
        unattempted_count=result["unattempted"],
        negative_marks_total=result["negative_marks"],
        section_analysis=result["section_analysis"],
        time_taken_seconds=time_taken,
    )


@router.get("/history", response_model=List[Dict])
def exam_history(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    sessions = (
        db.query(ExamSession)
        .filter(ExamSession.user_id == current_user.id)
        .order_by(ExamSession.started_at.desc())
        .limit(20)
        .all()
    )
    return [
        {
            "id": s.id,
            "exam_type": s.exam_type,
            "status": s.status,
            "score": s.score,
            "max_score": s.max_score,
            "correct_count": s.correct_count,
            "wrong_count": s.wrong_count,
            "started_at": s.started_at.isoformat() if s.started_at else None,
            "submitted_at": s.submitted_at.isoformat() if s.submitted_at else None,
        }
        for s in sessions
    ]
