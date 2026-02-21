from __future__ import annotations

import re
import fitz  # PyMuPDF


def clean_text(t: str) -> str:
    """Normalize PDF-extracted text for better downstream processing."""
    if not t:
        return ""

    # remove weird backspace markers from some PDFs
    t = t.replace("\b", " ")

    # join hyphenated line breaks: "semi-\nstructured" -> "semi-structured"
    t = re.sub(r"-\s*\n\s*", "-", t)

    # convert newlines to spaces
    t = re.sub(r"\s*\n\s*", " ", t)

    # collapse multiple spaces
    t = re.sub(r"\s{2,}", " ", t).strip()

    return t


def extract_pdf_text(pdf_bytes: bytes) -> dict:
    """
    Extract text from a PDF without any LLMs.
    Returns per-page text + a combined string.
    """
    doc = fitz.open(stream=pdf_bytes, filetype="pdf")

    pages = []
    full_text_parts = []

    for i in range(doc.page_count):
        page = doc.load_page(i)

        raw = page.get_text("text")
        text = clean_text(raw)

        pages.append(
            {
                "page_number": i + 1,
                "char_count": len(text),
                "text": text,
            }
        )

        if text:
            full_text_parts.append(text)

    full_text = "\n\n".join(full_text_parts).strip()

    return {
        "page_count": doc.page_count,
        "has_text": bool(full_text),
        "full_text_char_count": len(full_text),
        "pages": pages,
        "full_text": full_text,
    }