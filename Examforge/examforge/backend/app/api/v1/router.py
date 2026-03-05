from fastapi import APIRouter
from app.api.v1.endpoints import auth, questions, exam, analytics, ai, admin

api_router = APIRouter()

api_router.include_router(auth.router)
api_router.include_router(questions.router)
api_router.include_router(exam.router)
api_router.include_router(analytics.router)
api_router.include_router(ai.router)
api_router.include_router(admin.router)
