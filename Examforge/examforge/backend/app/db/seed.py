"""Seed database with sample questions for NEET and GATE."""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(__file__))))

from app.db.database import SessionLocal
from app.models.user import User
from app.models.question import Question, ExamType, QuestionType, DifficultyLevel
from app.core.security import hash_password

SAMPLE_NEET_QUESTIONS = [
    {
        "exam_type": ExamType.NEET,
        "question_type": QuestionType.MCQ,
        "subject": "Physics",
        "topic": "Laws of Motion",
        "difficulty_level": DifficultyLevel.MODERATE,
        "question_text": "A body of mass 5 kg is acted upon by two perpendicular forces 8N and 6N. The resultant acceleration of the body is:",
        "option_a": "2 m/s²",
        "option_b": "1.5 m/s²",
        "option_c": "2.5 m/s²",
        "option_d": "3 m/s²",
        "correct_answer": "C",
        "explanation": "Resultant force = √(8² + 6²) = √(64+36) = √100 = 10N. Acceleration = F/m = 10/5 = 2 m/s²",
        "marks": 4,
        "negative_marks": 1,
        "is_approved": True,
    },
    {
        "exam_type": ExamType.NEET,
        "question_type": QuestionType.MCQ,
        "subject": "Chemistry",
        "topic": "Chemical Bonding",
        "difficulty_level": DifficultyLevel.EASY,
        "question_text": "The number of sigma bonds in P4O10 is:",
        "option_a": "6",
        "option_b": "16",
        "option_c": "20",
        "option_d": "4",
        "correct_answer": "C",
        "explanation": "P4O10 has 4 P-O single bonds per P plus bridging oxygens, totaling 16 P-O sigma bonds + 4 P=O. Total sigma bonds = 20.",
        "marks": 4,
        "negative_marks": 1,
        "is_approved": True,
    },
    {
        "exam_type": ExamType.NEET,
        "question_type": QuestionType.MCQ,
        "subject": "Biology",
        "topic": "Cell Biology",
        "difficulty_level": DifficultyLevel.EASY,
        "question_text": "Which of the following is the powerhouse of the cell?",
        "option_a": "Nucleus",
        "option_b": "Ribosome",
        "option_c": "Mitochondria",
        "option_d": "Golgi apparatus",
        "correct_answer": "C",
        "explanation": "Mitochondria produces ATP through cellular respiration, providing energy to the cell.",
        "marks": 4,
        "negative_marks": 1,
        "is_approved": True,
    },
]

SAMPLE_GATE_QUESTIONS = [
    {
        "exam_type": ExamType.GATE,
        "question_type": QuestionType.MCQ,
        "subject": "Computer Science",
        "topic": "Algorithms",
        "difficulty_level": DifficultyLevel.MODERATE,
        "question_text": "The time complexity of building a heap from n elements is:",
        "option_a": "O(n log n)",
        "option_b": "O(n²)",
        "option_c": "O(n)",
        "option_d": "O(log n)",
        "correct_answer": "C",
        "explanation": "Building a heap using the heapify procedure takes O(n) time, not O(n log n), because most elements are at the bottom levels of the tree.",
        "marks": 2,
        "negative_marks": 0.67,
        "is_approved": True,
    },
    {
        "exam_type": ExamType.GATE,
        "question_type": QuestionType.NAT,
        "subject": "Computer Science",
        "topic": "Operating Systems",
        "difficulty_level": DifficultyLevel.HARD,
        "question_text": "Consider a system with 4 processes and 3 resource types. If the maximum resource requirement matrix is given, what is the minimum number of instances of resource type R1 needed to avoid deadlock?",
        "option_a": None,
        "option_b": None,
        "option_c": None,
        "option_d": None,
        "correct_answer": "NAT:7",
        "explanation": "Using Banker's algorithm, we need at least 7 instances of R1 to ensure safe state.",
        "marks": 2,
        "negative_marks": 0,
        "is_approved": True,
    },
]


def seed():
    db = SessionLocal()
    try:
        # Create admin user
        admin = db.query(User).filter(User.email == "admin@examforge.com").first()
        if not admin:
            admin = User(
                email="admin@examforge.com",
                username="admin",
                hashed_password=hash_password("Admin@123"),
                full_name="ExamForge Admin",
                is_admin=True,
                is_active=True,
            )
            db.add(admin)

        # Create test student
        student = db.query(User).filter(User.email == "student@examforge.com").first()
        if not student:
            student = User(
                email="student@examforge.com",
                username="student",
                hashed_password=hash_password("Student@123"),
                full_name="Test Student",
                is_admin=False,
                is_active=True,
            )
            db.add(student)

        # Seed questions
        for q_data in SAMPLE_NEET_QUESTIONS + SAMPLE_GATE_QUESTIONS:
            q = Question(**q_data)
            db.add(q)

        db.commit()
        print("✅ Database seeded successfully!")
    except Exception as e:
        db.rollback()
        print(f"❌ Seed failed: {e}")
        raise
    finally:
        db.close()


if __name__ == "__main__":
    seed()
