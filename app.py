from __future__ import annotations

from fastapi import FastAPI, UploadFile, File, HTTPException
from pdf_extraction import extract_pdf_text

from crew_summarizer import summarize_with_crewai
from pdf_extraction import extract_pdf_text

app = FastAPI(title="PDF Extract POC (No LLM)")


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/extract")
async def extract(file: UploadFile = File(...)):
    if not file.filename.lower().endswith(".pdf"):
        raise HTTPException(status_code=400, detail="Please upload a .pdf file")

    pdf_bytes = await file.read()
    if not pdf_bytes:
        raise HTTPException(status_code=400, detail="Empty file")

    result = extract_pdf_text(pdf_bytes)

    # Helpful hint for scanned PDFs (still no LLM)
    if not result["has_text"]:
        result["note"] = (
            "No extractable text found. This often means the PDF is scanned images. "
            "If you want, we can add OCR (Tesseract) as a fallback (still no LLM)."
        )

    return result


@app.post("/summarize")
async def summarize(file: UploadFile = File(...)):
    try:
        pdf_bytes = await file.read()
        extracted = extract_pdf_text(pdf_bytes)

        if not extracted["has_text"]:
            raise HTTPException(status_code=400, detail="No extractable text found (likely scanned PDF).")

        result = summarize_with_crewai(extracted["full_text"])

        return {
            "page_count": extracted["page_count"],
            "full_text_char_count": extracted["full_text_char_count"],
            "summary_model": result["model"],
            "chunks_used": result.get("chunks_used"),
            "summary": result["summary"],
        }

    except RuntimeError as e:
        msg = str(e)
        if "GEMINI_QUOTA_EXCEEDED" in msg:
            raise HTTPException(status_code=429, detail=msg)
        raise HTTPException(status_code=500, detail=msg)