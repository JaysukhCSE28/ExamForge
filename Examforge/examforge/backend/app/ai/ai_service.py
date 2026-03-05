import json
from typing import Optional
from openai import AsyncOpenAI

from app.core.config import settings
from app.schemas import (
    AIExplanationResponse, AIGenerateQuestionsRequest,
    AIPredictDifficultyRequest, QuestionCreate
)

client = AsyncOpenAI(api_key=settings.OPENAI_API_KEY)


# ─── AI Explanation ───────────────────────────────────────────────────────────

async def generate_explanation(question, user_answer: Optional[str]) -> AIExplanationResponse:
    options = {
        "A": question.option_a or "",
        "B": question.option_b or "",
        "C": question.option_c or "",
        "D": question.option_d or "",
    }
    prompt = f"""You are an expert {question.exam_type} tutor.

Question: {question.question_text}

Options:
A) {options['A']}
B) {options['B']}
C) {options['C']}
D) {options['D']}

Correct Answer: {question.correct_answer}
{"User answered: " + user_answer if user_answer else ""}
Subject: {question.subject} | Topic: {question.topic}

Provide a comprehensive explanation in JSON format:
{{
  "explanation": "Clear explanation of why the correct answer is right",
  "step_by_step": ["Step 1: ...", "Step 2: ...", "Step 3: ..."],
  "key_concepts": ["Concept 1", "Concept 2"],
  "related_topics": ["Topic 1", "Topic 2"],
  "why_others_wrong": {{"A": "...", "B": "...", "C": "...", "D": "..."}}
}}

Return ONLY valid JSON."""

    response = await client.chat.completions.create(
        model=settings.AI_MODEL,
        messages=[{"role": "user", "content": prompt}],
        max_tokens=settings.AI_MAX_TOKENS,
        response_format={"type": "json_object"},
    )

    data = json.loads(response.choices[0].message.content)
    return AIExplanationResponse(
        explanation=data.get("explanation", ""),
        step_by_step=data.get("step_by_step", []),
        key_concepts=data.get("key_concepts", []),
        related_topics=data.get("related_topics", []),
    )


# ─── AI Question Generator ────────────────────────────────────────────────────

async def generate_questions_ai(request: AIGenerateQuestionsRequest) -> list[QuestionCreate]:
    prompt = f"""You are an expert {request.exam_type} question creator.

Generate {request.count} high-quality {request.question_type} questions for:
- Exam: {request.exam_type}
- Subject: {request.subject}
- Topic: {request.topic}
- Difficulty Level: {request.difficulty}/5 (1=Very Easy, 5=Hard)

Return JSON array of questions:
[{{
  "question_text": "...",
  "option_a": "...",
  "option_b": "...",
  "option_c": "...",
  "option_d": "...",
  "correct_answer": "A|B|C|D",
  "explanation": "Detailed explanation...",
  "marks": 4,
  "negative_marks": 1,
  "tags": ["tag1", "tag2"]
}}]

Make questions scientifically accurate and exam-appropriate. Return ONLY JSON."""

    response = await client.chat.completions.create(
        model=settings.AI_MODEL,
        messages=[{"role": "user", "content": prompt}],
        max_tokens=settings.AI_MAX_TOKENS * 2,
        response_format={"type": "json_object"},
    )

    content = response.choices[0].message.content
    data = json.loads(content)
    questions_data = data if isinstance(data, list) else data.get("questions", [])

    questions = []
    for q in questions_data:
        questions.append(QuestionCreate(
            exam_type=request.exam_type,
            question_type=request.question_type,
            subject=request.subject,
            topic=request.topic,
            difficulty=request.difficulty,
            question_text=q["question_text"],
            option_a=q.get("option_a"),
            option_b=q.get("option_b"),
            option_c=q.get("option_c"),
            option_d=q.get("option_d"),
            correct_answer=q["correct_answer"],
            explanation=q.get("explanation"),
            marks=q.get("marks", 4.0),
            negative_marks=q.get("negative_marks", 1.0),
            tags=q.get("tags", []),
        ))
    return questions


# ─── AI Difficulty Predictor ──────────────────────────────────────────────────

async def predict_difficulty(request: AIPredictDifficultyRequest) -> dict:
    options_text = ""
    if request.options:
        options_text = "\n".join(
            f"{chr(65+i)}) {opt}" for i, opt in enumerate(request.options)
        )

    prompt = f"""You are an expert {request.exam_type} examiner.
    
Assess the difficulty of this question on a scale of 1-5:
1 = Very Easy (basic recall)
2 = Easy (simple application)
3 = Moderate (standard exam level)
4 = Exam Level (challenging, requires deep understanding)
5 = Hard (expert level, multi-step reasoning)

Question: {request.question_text}
{options_text}

Return JSON: {{"difficulty": 1-5, "reasoning": "...", "cognitive_level": "recall|comprehension|application|analysis|synthesis"}}"""

    response = await client.chat.completions.create(
        model=settings.AI_MODEL,
        messages=[{"role": "user", "content": prompt}],
        max_tokens=300,
        response_format={"type": "json_object"},
    )
    return json.loads(response.choices[0].message.content)


# ─── AI Study Plan ────────────────────────────────────────────────────────────

async def generate_study_plan(user, stats: dict) -> dict:
    weak_topics = [t["topic"] for t in stats.get("weak_topics", [])]
    prompt = f"""Create a 4-week personalized study plan for a {user.target_exam} aspirant.

Student Profile:
- Current Level: {user.current_level}/5
- Average Score: {stats.get('avg_score', 0):.1f}%
- Weakest Topics: {', '.join(weak_topics[:5]) if weak_topics else 'Not enough data'}

Return a JSON study plan:
{{
  "weeks": [
    {{
      "week": 1,
      "focus": "...",
      "daily_plan": [
        {{"day": "Monday", "topics": [...], "practice_questions": 50, "duration_hours": 4}}
      ]
    }}
  ],
  "overall_strategy": "...",
  "quick_tips": ["tip1", "tip2", "tip3"]
}}"""

    response = await client.chat.completions.create(
        model=settings.AI_MODEL,
        messages=[{"role": "user", "content": prompt}],
        max_tokens=settings.AI_MAX_TOKENS * 2,
        response_format={"type": "json_object"},
    )
    return json.loads(response.choices[0].message.content)
