from pydantic import BaseModel
from typing import Optional, Dict, List, Any
from datetime import datetime


class StartExamRequest(BaseModel):
    exam_type: str  # NEET or GATE
    custom_subjects: Optional[Dict[str, int]] = None  # override subject counts


class SubmitAnswerRequest(BaseModel):
    question_id: int
    answer: str  # A/B/C/D or comma-sep for MSQ or numeric for NAT
    time_spent_seconds: int = 0


class FlagQuestionRequest(BaseModel):
    question_id: int
    flagged: bool


class SubmitExamRequest(BaseModel):
    session_id: int
    time_remaining_seconds: int = 0


class ExamResultResponse(BaseModel):
    session_id: int
    exam_type: str
    score: float
    max_score: float
    percentage: float
    correct_count: int
    wrong_count: int
    unattempted_count: int
    negative_marks_total: float
    section_analysis: Dict[str, Any]
    time_taken_seconds: int
    predicted_rank: Optional[int] = None
    percentile: Optional[float] = None

    class Config:
        from_attributes = True


class ExamSessionResponse(BaseModel):
    id: int
    exam_type: str
    status: str
    question_ids: List[int]
    answers: Dict
    flagged_questions: List[int]
    total_questions: int
    duration_seconds: int
    time_remaining_seconds: int
    tab_switch_count: int
    started_at: datetime

    class Config:
        from_attributes = True
