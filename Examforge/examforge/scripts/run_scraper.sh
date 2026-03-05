#!/bin/bash
# Usage: ./scripts/run_scraper.sh <pdf_path_or_url> <exam_type> <subject>
# Example: ./scripts/run_scraper.sh "path/to/neet2023.pdf" NEET Physics

PDF="${1:-}"
EXAM_TYPE="${2:-NEET}"
SUBJECT="${3:-Physics}"
OUTPUT="output_${EXAM_TYPE}_$(date +%s).json"

cd backend
python -m app.scraper.pdf_scraper "$PDF" "$EXAM_TYPE" "$SUBJECT" "../$OUTPUT"
echo "Questions extracted to: $OUTPUT"
echo "Upload via Admin Dashboard → Import Scraped"
