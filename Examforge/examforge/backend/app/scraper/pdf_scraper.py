"""
PDF Question Scraper
Extracts MCQ questions from NEET/GATE previous year papers.
"""
import re
import json
import pdfplumber
from pathlib import Path
from typing import List, Dict, Optional
import requests
from bs4 import BeautifulSoup


class PDFQuestionExtractor:
    """Extract structured questions from exam PDFs."""

    MCQ_PATTERNS = [
        r'(\d+)\.\s+(.*?)\n\s*(?:\(A\)|A\.)\s+(.*?)\n\s*(?:\(B\)|B\.)\s+(.*?)\n\s*(?:\(C\)|C\.)\s+(.*?)\n\s*(?:\(D\)|D\.)\s+(.*?)(?=\n\d+\.|\Z)',
        r'Q\.?\s*(\d+)\s+(.*?)\nOptions?:?\n\s*[aA]\)\s*(.*?)\n\s*[bB]\)\s*(.*?)\n\s*[cC]\)\s*(.*?)\n\s*[dD]\)\s*(.*?)(?=Q\.?\s*\d+|\Z)',
    ]

    def extract_from_pdf(self, pdf_path: str) -> List[Dict]:
        """Extract questions from a PDF file."""
        questions = []
        full_text = ""

        with pdfplumber.open(pdf_path) as pdf:
            for page in pdf.pages:
                text = page.extract_text()
                if text:
                    full_text += text + "\n"

        # Try each pattern
        for pattern in self.MCQ_PATTERNS:
            matches = re.findall(pattern, full_text, re.DOTALL | re.IGNORECASE)
            if matches:
                for match in matches:
                    q = self._parse_match(match)
                    if q:
                        questions.append(q)
                if questions:
                    break

        # Fallback: simple line-by-line parsing
        if not questions:
            questions = self._parse_simple(full_text)

        return questions

    def _parse_match(self, match) -> Optional[Dict]:
        try:
            q_num, q_text, opt_a, opt_b, opt_c, opt_d = match
            return {
                "question_text": q_text.strip(),
                "option_a": opt_a.strip(),
                "option_b": opt_b.strip(),
                "option_c": opt_c.strip(),
                "option_d": opt_d.strip(),
                "correct_answer": "",  # Needs manual/AI verification
                "explanation": "",
                "needs_review": True,
            }
        except (ValueError, AttributeError):
            return None

    def _parse_simple(self, text: str) -> List[Dict]:
        """Simple fallback parser for structured text."""
        questions = []
        lines = text.split('\n')
        current_q = None

        for line in lines:
            line = line.strip()
            if not line:
                continue

            # Detect question start
            q_match = re.match(r'^(\d+)[.)]\s+(.+)', line)
            if q_match and len(line) > 20:
                if current_q:
                    questions.append(current_q)
                current_q = {
                    "question_text": q_match.group(2),
                    "option_a": None, "option_b": None,
                    "option_c": None, "option_d": None,
                    "correct_answer": "",
                    "needs_review": True,
                }
                continue

            if current_q:
                opt = re.match(r'^[(\[]?([ABCDabcd])[.)\]]\s+(.+)', line)
                if opt:
                    letter = opt.group(1).upper()
                    val = opt.group(2)
                    current_q[f"option_{letter.lower()}"] = val

        if current_q:
            questions.append(current_q)

        return questions


class ExamPaperScraper:
    """Scrape exam papers from public websites."""

    NEET_SOURCES = [
        "https://www.nta.ac.in/ExamAdvanceInformation",
        "https://allen.ac.in/exam-preparation/neet-previous-year-question-papers",
    ]

    GATE_SOURCES = [
        "https://gate2024.iisc.ac.in/previous-year-question-papers/",
    ]

    def __init__(self):
        self.extractor = PDFQuestionExtractor()
        self.session = requests.Session()
        self.session.headers.update({
            "User-Agent": "Mozilla/5.0 (Educational Research Bot)"
        })

    def scrape_and_extract(self, pdf_url: str, exam_type: str, subject: str = None) -> List[Dict]:
        """Download PDF from URL and extract questions."""
        try:
            response = self.session.get(pdf_url, timeout=30)
            response.raise_for_status()

            # Save temp file
            tmp_path = f"/tmp/exam_paper_{hash(pdf_url)}.pdf"
            with open(tmp_path, 'wb') as f:
                f.write(response.content)

            questions = self.extractor.extract_from_pdf(tmp_path)

            # Enrich with metadata
            for q in questions:
                q["exam_type"] = exam_type
                q["subject"] = subject or "Unknown"
                q["source"] = pdf_url
                q["is_approved"] = False  # Requires admin approval
                q["needs_review"] = True

            return questions

        except Exception as e:
            print(f"Scraper error for {pdf_url}: {e}")
            return []

    def save_to_json(self, questions: List[Dict], output_path: str):
        """Save extracted questions to JSON for review."""
        with open(output_path, 'w') as f:
            json.dump(questions, f, indent=2)
        print(f"Saved {len(questions)} questions to {output_path}")


def run_scraper(pdf_path_or_url: str, exam_type: str, subject: str, output_json: str):
    """CLI entry point for the scraper."""
    scraper = ExamPaperScraper()

    if pdf_path_or_url.startswith("http"):
        questions = scraper.scrape_and_extract(pdf_path_or_url, exam_type, subject)
    else:
        extractor = PDFQuestionExtractor()
        questions = extractor.extract_from_pdf(pdf_path_or_url)
        for q in questions:
            q["exam_type"] = exam_type
            q["subject"] = subject
            q["is_approved"] = False

    scraper.save_to_json(questions, output_json)
    return questions


if __name__ == "__main__":
    import sys
    if len(sys.argv) >= 5:
        run_scraper(sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4])
    else:
        print("Usage: python pdf_scraper.py <pdf_path_or_url> <exam_type> <subject> <output.json>")
