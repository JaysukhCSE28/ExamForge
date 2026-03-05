from pydantic import BaseModel, EmailStr, Field, validator
from typing import Optional, List, Dict, Any
from datetime import datetime
from enum import Enum


# ─── Enums ────────────────────────────────────────────────────────────────────

class ExamTypeSchema(str, Enum):
    NEET = "NEET"
    GATE = "GATE"


class QuestionTypeSchema(str, Enum):
    MCQ = "MCQ"
    MSQ = "MSQ"
    NAT = "NAT"


class DifficultySchema(int, Enum):
    VERY_EASY = 1
    EASY = 2
    MODERATE = 3
    EXAM_LEVEL = 4
    HARD = 5


# ─── Auth Schemas ─────────────────────────────────────────────────────────────

class UserRegister(BaseModel):
    email: EmailStr
    username: str = Field(..., min_length=3, max_length=50)
    password: str = Field(..., min_length=8)
    full_name: Optional[str] = None
    target_exam: ExamTypeSchema = ExamTypeSchema.NEET


class UserLogin(BaseModel):
    email: EmailStr
    password: str


class TokenResponse(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"
    user: "UserOut"


class UserOut(BaseModel):
    id: int
    email: str
    username: str
    full_name: Optional[str]
    is_admin: bool
    target_exam: str
    current_level: int
    created_at: datetime

    class Config:
        from_attributes = True


class UserUpdate(BaseModel):
    full_name: Optional[str] = None
    target_exam: Optional[ExamTypeSchema] = None
    username: Optional[str] = None


# ─── Question Schemas ─────────────────────────────────────────────────────────

class QuestionCreate(BaseModel):
    exam_type: ExamTypeSchema
    question_type: QuestionTypeSchema = QuestionTypeSchema.MCQ
    subject: str
    topic: str
    subtopic: Optional[str] = None
    difficulty: int = Field(3, ge=1, le=5)
    question_text: str
    question_image: Optional[str] = None
    option_a: Optional[str] = None
    option_b: Optional[str] = None
    option_c: Optional[str] = None
    option_d: Optional[str] = None
    correct_answer: str
    correct_answers_msq: Optional[List[str]] = None
    nat_answer_range: Optional[Dict[str, float]] = None
    marks: float = 4.0
    negative_marks: float = 1.0
    explanation: Optional[str] = None
    year: Optional[int] = None
    source: Optional[str] = None
    tags: Optional[List[str]] = None


class QuestionUpdate(BaseModel):
    subject: Optional[str] = None
    topic: Optional[str] = None
    difficulty: Optional[int] = Field(None, ge=1, le=5)
    question_text: Optional[str] = None
    option_a: Optional[str] = None
    option_b: Optional[str] = None
    option_c: Optional[str] = None
    option_d: Optional[str] = None
    correct_answer: Optional[str] = None
    explanation: Optional[str] = None
    status: Optional[str] = None


class QuestionOut(BaseModel):
    id: int
    exam_type: str
    question_type: str
    subject: str
    topic: str
    subtopic: Optional[str]
    difficulty: int
    question_text: str
    question_image: Optional[str]
    option_a: Optional[str]
    option_b: Optional[str]
    option_c: Optional[str]
    option_d: Optional[str]
    marks: float
    negative_marks: float
    year: Optional[int]
    source: Optional[str]
    status: str
    is_ai_generated: bool

    class Config:
        from_attributes = True


class QuestionWithAnswer(QuestionOut):
    correct_answer: str
    correct_answers_msq: Optional[List[str]]
    nat_answer_range: Optional[Dict[str, float]]
    explanation: Optional[str]


# ─── Exam Session Schemas ─────────────────────────────────────────────────────

class ExamSessionCreate(BaseModel):
    exam_type: ExamTypeSchema
    difficulty_level: Optional[int] = None  # None = adaptive
    custom_subjects: Optional[Dict[str, int]] = None  # Override question count per subject


class ExamSessionOut(BaseModel):
    id: int
    exam_type: str
    session_name: str
    total_questions: int
    duration_minutes: int
    difficulty_level: int
    subject_distribution: Dict[str, Any]
    status: str
    started_at: datetime
    questions: List[QuestionOut]

    class Config:
        from_attributes = True


class AnswerSubmit(BaseModel):
    question_id: int
    given_answer: Optional[str] = None  # None = unattempted
    time_spent_seconds: int = 0
    is_marked_review: bool = False


class ExamSubmit(BaseModel):
    session_id: int
    answers: List[AnswerSubmit]
    time_spent_seconds: int
    tab_switches: int = 0


class ExamResult(BaseModel):
    session_id: int
    exam_type: str
    total_marks: float
    obtained_marks: float
    correct_count: int
    incorrect_count: int
    unattempted_count: int
    accuracy: float
    time_spent_seconds: int
    subject_results: Dict[str, Any]
    percentile_estimate: Optional[float]
    rank_estimate: Optional[int]
    question_details: List[Dict[str, Any]]


# ─── Analytics Schemas ────────────────────────────────────────────────────────

class TopicAccuracy(BaseModel):
    topic: str
    subject: str
    attempted: int
    correct: int
    accuracy: float
    avg_time: float


class DashboardStats(BaseModel):
    total_exams: int
    avg_score: float
    best_score: float
    current_streak: int
    total_time_spent: int
    current_level: int
    predicted_score: Optional[float]
    weak_topics: List[TopicAccuracy]
    strong_topics: List[TopicAccuracy]
    recent_sessions: List[Dict[str, Any]]
    score_trend: List[Dict[str, Any]]
    subject_accuracy: Dict[str, float]
    difficulty_performance: Dict[str, float]


# ─── AI Schemas ───────────────────────────────────────────────────────────────

class AIExplanationRequest(BaseModel):
    question_id: int
    user_answer: Optional[str] = None


class AIExplanationResponse(BaseModel):
    explanation: str
    step_by_step: List[str]
    key_concepts: List[str]
    related_topics: List[str]


class AIGenerateQuestionsRequest(BaseModel):
    exam_type: ExamTypeSchema
    subject: str
    topic: str
    difficulty: int = 3
    count: int = Field(5, ge=1, le=20)
    question_type: QuestionTypeSchema = QuestionTypeSchema.MCQ


class AIPredictDifficultyRequest(BaseModel):
    question_text: str
    options: Optional[List[str]] = None
    exam_type: ExamTypeSchema


# ─── Admin Schemas ────────────────────────────────────────────────────────────

class AdminUserUpdate(BaseModel):
    is_active: Optional[bool] = None
    is_admin: Optional[bool] = None
    current_level: Optional[int] = Field(None, ge=1, le=5)


class BulkQuestionApprove(BaseModel):
    question_ids: List[int]
    action: str  # "approve" or "reject"


class PaginatedResponse(BaseModel):
    items: List[Any]
    total: int
    page: int
    per_page: int
    pages: int


TokenResponse.model_rebuild()
