#!/usr/bin/env python3
"""
PDF Text Extraction Test Script

We extract text only. Claude's vision API will handle diagram evaluation in answer sheets.

This script tests PDF text extraction using PyMuPDF (fitz).

Usage:
    python tests/test_pdf_extraction.py <path_to_pdf>

Example:
    python tests/test_pdf_extraction.py /path/to/textbook.pdf
    python tests/test_pdf_extraction.py tests/test_data/sample.pdf
"""

import sys
from pathlib import Path

import fitz  # PyMuPDF


# Output directories
SCRIPT_DIR = Path(__file__).parent
TEST_OUTPUT_DIR = SCRIPT_DIR / "test_output"
TEXT_OUTPUT_FILE = TEST_OUTPUT_DIR / "text.txt"


def setup_output_directories():
    """Create output directories if they don't exist."""
    TEST_OUTPUT_DIR.mkdir(parents=True, exist_ok=True)


def estimate_tokens(text: str) -> int:
    """
    Estimate the number of tokens in the text.
    Rough estimate: ~4 characters per token for English text.
    """
    return len(text) // 4


def count_words(text: str) -> int:
    """Count the number of words in the text."""
    return len(text.split())


def extract_text_from_pdf(doc: fitz.Document) -> str:
    """Extract all text from a PDF document with clear page markers."""
    text_parts = []
    
    for page_num, page in enumerate(doc, start=1):
        page_text = page.get_text()
        
        # Add clear page marker
        page_header = f"\n{'='*60}\n"
        page_header += f"PAGE {page_num}\n"
        page_header += f"{'='*60}\n\n"
        
        text_parts.append(page_header + page_text.strip())
    
    return "\n".join(text_parts)


def process_pdf(pdf_path: str):
    """Process a PDF file: extract text only."""
    pdf_path = Path(pdf_path)
    
    # Validate input file
    if not pdf_path.exists():
        print(f"Error: File not found: {pdf_path}")
        sys.exit(1)
    
    if pdf_path.suffix.lower() != ".pdf":
        print(f"Error: File is not a PDF: {pdf_path}")
        sys.exit(1)
    
    print(f"Processing: {pdf_path}")
    print("=" * 60)
    
    # Setup output directories
    setup_output_directories()
    
    # Open PDF
    try:
        doc = fitz.open(pdf_path)
    except Exception as e:
        print(f"Error: Could not open PDF: {e}")
        sys.exit(1)
    
    num_pages = len(doc)
    
    # Extract text
    print("Extracting text...")
    extracted_text = extract_text_from_pdf(doc)
    
    # Calculate statistics
    text_length = len(extracted_text)
    word_count = count_words(extracted_text)
    estimated_tokens = estimate_tokens(extracted_text)
    
    # Save text to file
    with open(TEXT_OUTPUT_FILE, "w", encoding="utf-8") as f:
        f.write(extracted_text)
    print(f"Saved to: {TEXT_OUTPUT_FILE}")
    print()
    
    # Close document
    doc.close()
    
    # Print statistics
    print("=" * 60)
    print("STATISTICS")
    print("=" * 60)
    print(f"  PDF File:         {pdf_path.name}")
    print(f"  Number of Pages:  {num_pages}")
    print(f"  Characters:       {text_length:,}")
    print(f"  Words:            {word_count:,}")
    print(f"  Estimated Tokens: {estimated_tokens:,}")
    print()
    print(f"  Output File:      {TEXT_OUTPUT_FILE}")
    print("=" * 60)
    print()
    print("Note: Text extraction only. Claude's vision API will handle")
    print("      diagram evaluation in answer sheets.")


def main():
    """Main entry point."""
    if len(sys.argv) != 2:
        print("Usage: python test_pdf_extraction.py <path_to_pdf>")
        print()
        print("Example:")
        print("  python tests/test_pdf_extraction.py /path/to/textbook.pdf")
        print("  python tests/test_pdf_extraction.py tests/test_data/sample.pdf")
        print()
        print("Note: We extract text only. Claude's vision API will handle")
        print("      diagram evaluation in answer sheets.")
        sys.exit(1)
    
    pdf_path = sys.argv[1]
    process_pdf(pdf_path)


if __name__ == "__main__":
    main()
