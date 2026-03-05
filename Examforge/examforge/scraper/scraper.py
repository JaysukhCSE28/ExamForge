"""
ExamForge PDF Scraper
Downloads and extracts MCQ questions from NEET/GATE exam papers.
"""
import re
import json
import asyncio
import hashlib
import logging
from pathlib import Path
from typing import Optional
from datetime import datetime

import httpx
import pdfplumber
from sqlalchemy.ext.asyncio import AsyncSession

logger = logging.getLogger(__name__)

# ─── Known Paper Sources ──────────────────────────────────────────────────────

PAPER_SOURCES = {
    "NEET": [
        {
            "url": "https://example.com/neet-2023.pdf",
            "year": 2023,
            "source": "NEET 2023"
        },
        # Add real URLs here
    ],
    "GATE": [
        {
            "url": "https://example.com/gate-cs-2023.pdf",
            "year": 2023,
            "source": "GATE CS 2023",
            "subject": "Computer Science"
        },
    ]
}


# ─── PDF Downloader ───────────────────────────────────────────────────────────

class PDFDownloader:
    def __init__(self, download_dir: str = "/tmp/examforge_pdfs"):
        self.download_dir = Path(download_dir)
        self.download_dir.mkdir(parents=True, exist_ok=True)

    async def download(self, url: str) -> Optional[Path]:
        file_hash = hashlib.md5(url.encode()).hexdigest()
        local_path = self.download_dir / f"{file_hash}.pdf"

        if local_path.exists():
            logger.info(f"Using cached PDF: {local_path}")
            return local_path

        try:
            async with httpx.AsyncClient(timeout=60.0, follow_redirects=True) as client:
                response = await client.get(url, headers={
                    "User-Agent": "Mozilla/5.0 (compatible; ExamForge/1.0)"
                })
                response.raise_for_status()
                local_path.write_bytes(response.content)
                logger.info(f"Downloaded PDF to {local_path}")
                return local_path
        except Exception as e:
            logger.error(f"Failed to download {url}: {e}")
            return None


# ─── Question Extractor ───────────────────────────────────────────────────────

class QuestionExtractor:
    """Extracts MCQ questions from exam PDFs using pattern matching."""

    # Patterns for question detection
    QUESTION_PATTERNS = [
        r"(\d+)\.\s+(.+?)(?=\n\s*(?:A\)|a\)|\(A\)))",
        r"Q\.?\s*(\d+)\.?\s*(.+?)(?=\n\s*(?:[Aa][\)\.]|\([Aa]\)))",
    ]

    OPTION_PATTERN = r"(?:[Aa][\)\.]\s*(.+?))\n\s*(?:[Bb][\)\.]\s*(.+?))\n\s*(?:[Cc][\)\.]\s*(.+?))\n\s*(?:[Dd][\)\.]\s*(.+?))"
    ANSWER_PATTERN = r"(?:Answer|Ans|KEY)\s*:?\s*([A-D])"

    def extract_from_pdf(self, pdf_path: Path, metadata: dict) -> list[dict]:
        """Extract questions from a PDF file."""
        questions = []
        try:
            with pdfplumber.open(pdf_path) as pdf:
                full_text = ""
                for page in pdf.pages:
                    text = page.extract_text() or ""
                    full_text += text + "\n"

            questions = self._parse_questions(full_text, metadata)
            logger.info(f"Extracted {len(questions)} questions from {pdf_path}")
        except Exception as e:
            logger.error(f"Error extracting from {pdf_path}: {e}")
        return questions

    def _parse_questions(self, text: str, metadata: dict) -> list[dict]:
        """Parse raw text into structured question dicts."""
        questions = []
        # Split by question number patterns
        blocks = re.split(r'\n(?=\d{1,3}[.)]\s)', text)

        for block in blocks:
            if len(block.strip()) < 20:
                continue
            question = self._parse_block(block, metadata)
            if question:
                questions.append(question)

        return questions

    def _parse_block(self, block: str, metadata: dict) -> Optional[dict]:
        """Parse a single question block."""
        lines = block.strip().split('\n')
        if not lines:
            return None

        # Extract question text (first few lines until options)
        question_lines = []
        options = {"A": "", "B": "", "C": "", "D": ""}
        answer = ""
        mode = "question"

        for line in lines:
            line = line.strip()
            opt_match = re.match(r'^([A-Da-d])[.)]\s+(.+)', line)
            ans_match = re.match(r'(?:Answer|Ans|KEY|Correct)\s*:?\s*([A-D])', line, re.IGNORECASE)

            if ans_match:
                answer = ans_match.group(1).upper()
            elif opt_match:
                mode = "options"
                opt_letter = opt_match.group(1).upper()
                options[opt_letter] = opt_match.group(2).strip()
            elif mode == "question":
                question_lines.append(line)

        question_text = ' '.join(question_lines)
        # Remove leading question number
        question_text = re.sub(r'^\d+[.)]\s*', '', question_text).strip()

        if len(question_text) < 10:
            return None
        if not any(options.values()):
            return None

        return {
            "question_text": question_text,
            "option_a": options.get("A", ""),
            "option_b": options.get("B", ""),
            "option_c": options.get("C", ""),
            "option_d": options.get("D", ""),
            "correct_answer": answer or "A",  # Default if not found
            "exam_type": metadata.get("exam_type", "NEET"),
            "subject": metadata.get("subject", "Unknown"),
            "topic": metadata.get("topic", "General"),
            "year": metadata.get("year"),
            "source": metadata.get("source", ""),
            "difficulty": 3,  # Will be updated by AI predictor
            "marks": 4.0,
            "negative_marks": 1.0,
        }


# ─── Main Scraper ─────────────────────────────────────────────────────────────

class ExamScraper:
    def __init__(self):
        self.downloader = PDFDownloader()
        self.extractor = QuestionExtractor()

    async def scrape_and_store(self, db: AsyncSession, exam_type: str):
        """Download papers and store extracted questions in DB."""
        sources = PAPER_SOURCES.get(exam_type, [])
        total_extracted = 0

        for source in sources:
            logger.info(f"Processing: {source['source']}")
            pdf_path = await self.downloader.download(source["url"])
            if not pdf_path:
                continue

            metadata = {
                "exam_type": exam_type,
                "year": source.get("year"),
                "source": source.get("source", ""),
                "subject": source.get("subject", "General"),
                "topic": "Mixed",
            }

            questions = self.extractor.extract_from_pdf(pdf_path, metadata)

            for q_data in questions:
                await self._store_scraped_question(db, q_data, source["url"])
                total_extracted += 1

        logger.info(f"Total questions scraped for {exam_type}: {total_extracted}")
        return total_extracted

    async def _store_scraped_question(self, db: AsyncSession, q_data: dict, source_url: str):
        """Store scraped question in pending review table."""
        from app.models import ScrapedQuestion
        scraped = ScrapedQuestion(
            source_url=source_url,
            raw_text=q_data.get("question_text", ""),
            parsed_data=q_data,
            status="pending",
        )
        db.add(scraped)
        await db.flush()


# ─── CLI Entry Point ──────────────────────────────────────────────────────────

async def run_scraper(exam_type: str = "NEET"):
    from app.db.session import AsyncSessionLocal
    async with AsyncSessionLocal() as db:
        scraper = ExamScraper()
        count = await scraper.scrape_and_store(db, exam_type)
        await db.commit()
        print(f"Scraped {count} questions for {exam_type}")


if __name__ == "__main__":
    import sys
    exam = sys.argv[1] if len(sys.argv) > 1 else "NEET"
    asyncio.run(run_scraper(exam))
