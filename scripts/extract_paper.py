#!/usr/bin/env python3
"""
Extract text from a PDF paper for benchmark coding.

Handles both text-based and scanned PDFs. Outputs clean text organized by page
with section headers preserved where possible.

Usage:
    python extract_paper.py <input_pdf> <output_txt>
    python extract_paper.py paper.pdf paper_text.txt
"""

import sys
import os


def extract_with_pdfplumber(pdf_path):
    """Primary extraction using pdfplumber (best for text-based PDFs with tables)."""
    import pdfplumber

    pages = []
    with pdfplumber.open(pdf_path) as pdf:
        for i, page in enumerate(pdf.pages):
            text = page.extract_text()
            if text and text.strip():
                pages.append(f"--- PAGE {i + 1} ---\n{text.strip()}")

            # Also extract tables separately for structured data
            tables = page.extract_tables()
            for j, table in enumerate(tables):
                if table:
                    table_text = format_table(table)
                    if table_text:
                        pages.append(f"--- TABLE (page {i + 1}, table {j + 1}) ---\n{table_text}")

    return "\n\n".join(pages)


def extract_with_pypdf(pdf_path):
    """Fallback extraction using pypdf."""
    from pypdf import PdfReader

    reader = PdfReader(pdf_path)
    pages = []
    for i, page in enumerate(reader.pages):
        text = page.extract_text()
        if text and text.strip():
            pages.append(f"--- PAGE {i + 1} ---\n{text.strip()}")

    return "\n\n".join(pages)


def extract_with_pdftotext(pdf_path):
    """Fallback using pdftotext command line tool (preserves layout)."""
    import subprocess

    result = subprocess.run(
        ["pdftotext", "-layout", pdf_path, "-"],
        capture_output=True,
        text=True
    )
    if result.returncode == 0 and result.stdout.strip():
        return result.stdout.strip()
    return None


def format_table(table):
    """Format an extracted table as readable text."""
    if not table or not any(table):
        return ""

    rows = []
    for row in table:
        if row:
            cleaned = [str(cell).strip() if cell else "" for cell in row]
            rows.append(" | ".join(cleaned))

    return "\n".join(rows)


def assess_extraction_quality(text):
    """Basic quality check on extracted text."""
    if not text:
        return 0.0

    # Check for common signs of poor extraction
    total_chars = len(text)
    if total_chars < 500:
        return 0.1  # Suspiciously short for an academic paper

    # Count recognizable English words as a rough quality measure
    words = text.split()
    if len(words) < 100:
        return 0.2

    # Check ratio of alphabetic characters to total (low ratio suggests garbled text)
    alpha_chars = sum(1 for c in text if c.isalpha())
    alpha_ratio = alpha_chars / total_chars if total_chars > 0 else 0

    return alpha_ratio


def main():
    if len(sys.argv) != 3:
        print("Usage: python extract_paper.py <input_pdf> <output_txt>")
        sys.exit(1)

    input_pdf = sys.argv[1]
    output_txt = sys.argv[2]

    if not os.path.exists(input_pdf):
        print(f"Error: File not found: {input_pdf}")
        sys.exit(1)

    print(f"Extracting text from: {input_pdf}")

    # Try extraction methods in order of quality
    text = None
    method_used = None

    # Method 1: pdfplumber (best for most academic papers)
    try:
        text = extract_with_pdfplumber(input_pdf)
        if text and assess_extraction_quality(text) > 0.5:
            method_used = "pdfplumber"
    except Exception as e:
        print(f"pdfplumber failed: {e}")

    # Method 2: pypdf fallback
    if not method_used:
        try:
            text = extract_with_pypdf(input_pdf)
            if text and assess_extraction_quality(text) > 0.5:
                method_used = "pypdf"
        except Exception as e:
            print(f"pypdf failed: {e}")

    # Method 3: pdftotext command line
    if not method_used:
        try:
            text = extract_with_pdftotext(input_pdf)
            if text and assess_extraction_quality(text) > 0.5:
                method_used = "pdftotext"
        except Exception as e:
            print(f"pdftotext failed: {e}")

    if not text or not method_used:
        print("Error: Could not extract readable text from PDF.")
        print("The PDF may be scanned/image-based and require OCR.")
        sys.exit(1)

    # Write output
    quality = assess_extraction_quality(text)
    header = (
        f"# Extracted Text\n"
        f"# Source: {os.path.basename(input_pdf)}\n"
        f"# Method: {method_used}\n"
        f"# Quality score: {quality:.2f}\n"
        f"# Pages with text: {text.count('--- PAGE')}\n"
        f"# Tables extracted: {text.count('--- TABLE')}\n\n"
    )

    with open(output_txt, "w", encoding="utf-8") as f:
        f.write(header + text)

    print(f"Extraction complete: {method_used}")
    print(f"Quality score: {quality:.2f}")
    print(f"Output: {output_txt}")


if __name__ == "__main__":
    main()
