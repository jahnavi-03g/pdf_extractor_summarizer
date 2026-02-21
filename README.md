# 📄 PDF Extraction + AI Summarization Demo

This project demonstrates a two-layer PDF processing pipeline:

## 🔹 1. Extraction Layer (No LLM)
- Uses **PyMuPDF**
- Extracts page-by-page text
- Works deterministically without AI

## 🔹 2. Summarization Layer (LLM-based)
- Uses **Gemma 3 (1B Instruction Tuned)**
- Summarizes extracted text
- Configurable model backend

---

## 🧠 Architecture

PDF → PyMuPDF Extraction → LLM Summarization → Structured Output

The system cleanly separates deterministic extraction from AI summarization.

---

## 🚀 Run Locally

### 1️⃣ Create virtual environment
```bash
python -m venv .venv
.venv\Scripts\activate  # Windows
```

### 2️⃣ Install dependencies
```bash
pip install -r requirements.txt
```

### 3️⃣ Set environment variable
Create a `.env` file:

```
GEMINI_API_KEY=your_api_key_here
```

### 4️⃣ Run Gradio UI
```bash
python gradio_app.py
```

---

## 🌐 Public Demo

Gradio share link can be generated with:

```python
demo.launch(share=True)
```

---

## 📦 Tech Stack

- FastAPI
- Gradio
- PyMuPDF
- CrewAI
- Google Generative AI (Gemma)
- Python

---

## ⚠️ Notes

For demo reliability, summarization is limited to a subset of the extracted text to remain within free-tier API limits.