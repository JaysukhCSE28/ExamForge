"""
Exam pattern generator for NEET and GATE.
Generates a balanced set of questions following official exam patterns.
"""
import random
from typing import List, Dict, Optional
from sqlalchemy.orm import Session
from app.models.question import Question, ExamType, DifficultyLevel
from app.models.user import User


# Official NEET Pattern
NEET_PATTERN = {
    "total_questions": 180,
    "duration_minutes": 200,
    "sections": {
        "Physics": {"count": 45, "marks": 4, "negative": 1},
        "Chemistry": {"count": 45, "marks": 4, "negative": 1},
        "Biology": {"count": 90, "marks": 4, "negative": 1},
    },
}

# Official GATE CS Pattern (adjust for other streams)
GATE_PATTERN = {
    "total_questions": 65,
    "duration_minutes": 180,
    "sections": {
        "General Aptitude": {
            "count": 10,
            "mcq_count": 5,
            "msq_nat_count": 5,
        },
        "Core": {
            "count": 55,
            "mcq_count": 25,
            "msq_nat_count": 30,
        },
    },
    "marks": {
        "1_mark_mcq": {"marks": 1, "negative": 0.33},
        "2_mark_mcq": {"marks": 2, "negative": 0.67},
        "msq": {"marks": 2, "negative": 0},
        "nat": {"marks": 2, "negative": 0},
    },
}


def get_difficulty_distribution(user_level: int) -> Dict[int, float]:
    """
    Returns probability distribution over difficulty levels 1-5
    based on user's current adaptive difficulty level.
    """
    distributions = {
        1: {1: 0.60, 2: 0.30, 3: 0.10, 4: 0.00, 5: 0.00},
        2: {1: 0.20, 2: 0.50, 3: 0.25, 4: 0.05, 5: 0.00},
        3: {1: 0.05, 2: 0.20, 3: 0.45, 4: 0.25, 5: 0.05},
        4: {1: 0.00, 2: 0.10, 3: 0.25, 4: 0.45, 5: 0.20},
        5: {1: 0.00, 2: 0.05, 3: 0.15, 4: 0.35, 5: 0.45},
    }
    return distributions.get(user_level, distributions[3])


def weighted_difficulty_sample(questions_by_difficulty: Dict[int, List], weights: Dict[int, float], count: int) -> List:
    """Sample questions using weighted difficulty distribution."""
    pool = []
    for diff_level, qs in questions_by_difficulty.items():
        weight = weights.get(diff_level, 0.2)
        quota = max(1, round(count * weight))
        sampled = random.sample(qs, min(quota, len(qs)))
        pool.extend(sampled)

    # If we have more than needed, trim; if less, fill from any available
    all_questions = [q for qs in questions_by_difficulty.values() for q in qs]
    if len(pool) < count:
        remaining = [q for q in all_questions if q not in pool]
        pool.extend(random.sample(remaining, min(count - len(pool), len(remaining))))

    random.shuffle(pool)
    return pool[:count]


def generate_neet_exam(db: Session, user: User) -> List[Question]:
    """Generate a full NEET exam (180 questions) with adaptive difficulty."""
    questions = []
    difficulty_weights = get_difficulty_distribution(user.current_difficulty_level)

    for subject, config in NEET_PATTERN["sections"].items():
        count = config["count"]
        subject_qs = db.query(Question).filter(
            Question.exam_type == ExamType.NEET,
            Question.subject == subject,
            Question.is_approved == True,
        ).all()

        if not subject_qs:
            continue

        by_difficulty: Dict[int, List] = {i: [] for i in range(1, 6)}
        for q in subject_qs:
            by_difficulty[q.difficulty_level].append(q)

        selected = weighted_difficulty_sample(by_difficulty, difficulty_weights, count)
        questions.extend(selected)

    random.shuffle(questions)
    return questions


def generate_gate_exam(db: Session, user: User) -> List[Question]:
    """Generate a full GATE exam (65 questions) with adaptive difficulty."""
    questions = []
    difficulty_weights = get_difficulty_distribution(user.current_difficulty_level)

    all_gate_qs = db.query(Question).filter(
        Question.exam_type == ExamType.GATE,
        Question.is_approved == True,
    ).all()

    if not all_gate_qs:
        return []

    by_difficulty: Dict[int, List] = {i: [] for i in range(1, 6)}
    for q in all_gate_qs:
        by_difficulty[q.difficulty_level].append(q)

    questions = weighted_difficulty_sample(by_difficulty, difficulty_weights, 65)
    random.shuffle(questions)
    return questions


def calculate_neet_score(responses: Dict[int, Dict]) -> Dict:
    """Calculate NEET score with +4/-1 marking."""
    total_score = 0.0
    correct = wrong = unattempted = 0
    negative_total = 0.0
    section_analysis = {}

    for q_id, resp in responses.items():
        subject = resp.get("subject", "Unknown")
        if subject not in section_analysis:
            section_analysis[subject] = {"correct": 0, "wrong": 0, "unattempted": 0, "score": 0.0}

        if not resp.get("answer"):
            unattempted += 1
            section_analysis[subject]["unattempted"] += 1
        elif resp["is_correct"]:
            correct += 1
            total_score += 4
            section_analysis[subject]["correct"] += 1
            section_analysis[subject]["score"] += 4
        else:
            wrong += 1
            total_score -= 1
            negative_total += 1
            section_analysis[subject]["wrong"] += 1
            section_analysis[subject]["score"] -= 1

    return {
        "score": total_score,
        "max_score": len(responses) * 4,
        "correct": correct,
        "wrong": wrong,
        "unattempted": unattempted,
        "negative_marks": negative_total,
        "section_analysis": section_analysis,
    }


def calculate_gate_score(responses: Dict[int, Dict]) -> Dict:
    """Calculate GATE score with variable marks."""
    total_score = 0.0
    correct = wrong = unattempted = 0
    negative_total = 0.0
    section_analysis = {}

    for q_id, resp in responses.items():
        subject = resp.get("subject", "Core")
        marks = resp.get("marks", 2)
        neg_marks = resp.get("negative_marks", 0.67)

        if subject not in section_analysis:
            section_analysis[subject] = {"correct": 0, "wrong": 0, "unattempted": 0, "score": 0.0}

        if not resp.get("answer"):
            unattempted += 1
            section_analysis[subject]["unattempted"] += 1
        elif resp["is_correct"]:
            correct += 1
            total_score += marks
            section_analysis[subject]["correct"] += 1
            section_analysis[subject]["score"] += marks
        else:
            question_type = resp.get("question_type", "MCQ")
            if question_type != "MSQ":  # No negative for MSQ/NAT
                wrong += 1
                total_score -= neg_marks
                negative_total += neg_marks
                section_analysis[subject]["wrong"] += 1
                section_analysis[subject]["score"] -= neg_marks

    return {
        "score": max(0, total_score),
        "max_score": 100,  # GATE is out of 100
        "correct": correct,
        "wrong": wrong,
        "unattempted": unattempted,
        "negative_marks": negative_total,
        "section_analysis": section_analysis,
    }
