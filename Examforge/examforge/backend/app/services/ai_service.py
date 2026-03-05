"""
AI-powered features using Anthropic Claude:
- Explanation generator
- Difficulty predictor
- Question generator
"""
import json
import anthropic
from typing import Optional, List, Dict
from app.core.config import settings

client = anthropic.Anthropic(api_key=settings.ANTHROPIC_API_KEY)
MODEL = "claude-opus-4-5"


async def generate_explanation(
    question_text: str,
    correct_answer: str,
    subject: str,
    topic: str,
    options: Optional[Dict] = None,
) -> str:
    """Generate a detailed AI explanation for a question."""
    options_text = ""
    if options:
        options_text = "\n".join([f"  {k}: {v}" for k, v in options.items() if v])

    prompt = f"""You are an expert {subject} teacher for competitive exams.

Question: {question_text}

{f'Options:\n{options_text}' if options_text else ''}

Correct Answer: {correct_answer}
Topic: {topic}

Provide a clear, detailed explanation (3-5 paragraphs) covering:
1. Why the correct answer is right
2. The underlying concept/formula/principle
3. Why each wrong option is incorrect (if MCQ)
4. Memory tips or shortcuts for future reference

Keep the explanation student-friendly and exam-focused."""

    message = client.messages.create(
        model=MODEL,
        max_tokens=1024,
        messages=[{"role": "user", "content": prompt}],
    )
    return message.content[0].text


async def predict_difficulty(
    question_text: str,
    subject: str,
    topic: str,
    exam_type: str,
) -> Dict:
    """Use AI to predict difficulty level 1-5 for a question."""
    prompt = f"""You are an expert exam analyst for {exam_type}.

Analyze this question and predict its difficulty for a student preparing for {exam_type}:

Question: {question_text}
Subject: {subject}
Topic: {topic}

Return ONLY a JSON object with these fields:
{{
  "difficulty_level": <integer 1-5>,
  "reasoning": "<brief explanation>",
  "concepts_tested": ["concept1", "concept2"],
  "estimated_time_seconds": <integer>
}}

Difficulty scale:
1 = Very Easy (straightforward recall)
2 = Easy (basic application)
3 = Moderate (multi-step reasoning)
4 = Exam Level (typical hard question)
5 = Hard (tricky, multi-concept, calculation-intensive)"""

    message = client.messages.create(
        model=MODEL,
        max_tokens=512,
        messages=[{"role": "user", "content": prompt}],
    )

    text = message.content[0].text
    # Strip markdown code blocks if present
    text = text.replace("```json", "").replace("```", "").strip()
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        return {"difficulty_level": 3, "reasoning": text, "concepts_tested": [], "estimated_time_seconds": 90}


async def generate_questions(
    exam_type: str,
    subject: str,
    topic: str,
    difficulty_level: int,
    count: int = 5,
    question_type: str = "MCQ",
) -> List[Dict]:
    """Generate new questions using AI."""
    difficulty_labels = {1: "very easy", 2: "easy", 3: "moderate", 4: "hard", 5: "very hard"}
    diff_label = difficulty_labels.get(difficulty_level, "moderate")

    prompt = f"""You are an expert question setter for {exam_type} competitive exam.

Generate {count} {diff_label} {question_type} questions for:
Subject: {subject}
Topic: {topic}

Return ONLY a JSON array. Each question object must have:
{{
  "question_text": "...",
  "option_a": "...",
  "option_b": "...",
  "option_c": "...",
  "option_d": "...",
  "correct_answer": "A" or "B" or "C" or "D",
  "explanation": "detailed explanation...",
  "difficulty_level": {difficulty_level}
}}

For NAT questions, set options to null and correct_answer to the numerical value.
Questions should be original, factually accurate, and appropriate for {exam_type}."""

    message = client.messages.create(
        model=MODEL,
        max_tokens=4096,
        messages=[{"role": "user", "content": prompt}],
    )

    text = message.content[0].text
    text = text.replace("```json", "").replace("```", "").strip()
    try:
        questions = json.loads(text)
        if isinstance(questions, list):
            return questions
        return []
    except json.JSONDecodeError:
        return []


async def analyze_performance_ai(performance_data: Dict) -> str:
    """Generate AI-powered performance analysis and study recommendations."""
    prompt = f"""You are an expert exam coach analyzing a student's performance.

Performance Data:
{json.dumps(performance_data, indent=2)}

Provide:
1. A brief performance summary (2-3 sentences)
2. Top 3 strongest areas
3. Top 3 weakest areas needing immediate attention
4. Specific study strategy recommendations
5. Predicted improvement timeline

Keep it motivating, specific, and actionable. Format as markdown."""

    message = client.messages.create(
        model=MODEL,
        max_tokens=1024,
        messages=[{"role": "user", "content": prompt}],
    )
    return message.content[0].text
