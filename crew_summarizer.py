from __future__ import annotations
import os, re, time
from dotenv import load_dotenv

import google.generativeai as genai
from google.api_core.exceptions import ResourceExhausted

load_dotenv()

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "").strip()
GEMINI_MODEL = os.getenv("GEMINI_MODEL", "models/gemini-2.0-flash-lite").strip()

genai.configure(api_key=GEMINI_API_KEY)


def gemini_generate(prompt: str) -> str:
    model = genai.GenerativeModel(GEMINI_MODEL)
    try:
        resp = model.generate_content(prompt)
        return (resp.text or "").strip()
    except ResourceExhausted as e:
        # surface a readable error up to FastAPI
        raise RuntimeError(f"GEMINI_QUOTA_EXCEEDED: {e}") from e


def chunk_text(text: str, chunk_size: int = 7000) -> list[str]:
    text = re.sub(r"\s+", " ", text).strip()
    return [text[i:i+chunk_size] for i in range(0, len(text), chunk_size)]


def summarize_with_crewai(full_text: str) -> dict:
    # 1) chunk
    chunks = chunk_text(full_text, chunk_size=7000)[:4]  # POC: first 4 chunks only

    # 2) summarize each chunk
    partial_summaries = []
    for idx, ch in enumerate(chunks, start=1):
        prompt = (
            f"Summarize chunk {idx}/{len(chunks)} from a research paper.\n"
            "Return 3-5 bullet points.\n\n"
            f"CHUNK:\n{ch}"
        )
        partial_summaries.append(gemini_generate(prompt))

    # 3) final summary from partials (much smaller input)
    final_prompt = (
        "You are given bullet summaries of chunks of a paper.\n"
        "Create a clean final summary in EXACTLY this format:\n"
        "TITLE: <one line>\n"
        "TL;DR: <2-3 sentences>\n"
        "KEY POINTS:\n"
        "- <bullet 1>\n"
        "- <bullet 2>\n"
        "- <bullet 3>\n"
        "LIMITATIONS:\n"
        "- <bullet 1>\n"
        "- <bullet 2>\n"
        "TAKEAWAY: <one sentence>\n\n"
        "CHUNK SUMMARIES:\n"
        + "\n\n".join(partial_summaries)
    )

    final = gemini_generate(final_prompt)

    return {"model": GEMINI_MODEL, "summary": final, "chunks_used": len(chunks)}