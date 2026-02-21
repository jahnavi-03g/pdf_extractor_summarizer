import json
import requests
import gradio as gr

API_BASE = "http://127.0.0.1:8000"

MODEL_CHOICES = [
    "",  # use server default
    "models/gemma-3-1b-it",
    "models/gemma-3-4b-it",
    "models/gemma-3-12b-it",
    "models/gemini-2.0-flash-lite",
    "models/gemini-2.5-flash",
]

def call_api(mode: str, pdf_path: str, model: str, chunks: int):
    if not pdf_path:
        return {"error": "No PDF provided"}, ""

    endpoint = "/extract" if mode == "Extract (no LLM)" else "/summarize"

    params = {}
    if endpoint == "/summarize":
        if model:
            params["model"] = model
        params["chunks"] = int(chunks)

    with open(pdf_path, "rb") as f:
        files = {"file": (pdf_path.split("\\")[-1], f, "application/pdf")}
        r = requests.post(API_BASE + endpoint, params=params, files=files, timeout=180)

    try:
        data = r.json()
    except Exception:
        data = {"error": f"Non-JSON response ({r.status_code})", "text": r.text}

    # nice text view
    if endpoint == "/extract":
        text_view = data.get("full_text", "")
    else:
        # adjust these keys based on your summarize response
        text_view = (
            data.get("final_summary")
            or data.get("summary")
            or data.get("result")
            or ""
        )

    return data, text_view


with gr.Blocks(title="PDF Extractor + Summarizer") as demo:
    gr.Markdown("# 📄 PDF Extractor + Summarizer\nUpload a PDF → Extract (PyMuPDF) or Summarize (Gemma/Gemini).")

    with gr.Row():
        pdf = gr.File(label="Upload PDF", file_types=[".pdf"], type="filepath")
        mode = gr.Radio(
            ["Extract (no LLM)", "Summarize (LLM)"],
            value="Extract (no LLM)",
            label="Mode",
        )

    with gr.Row():
        model = gr.Dropdown(MODEL_CHOICES, value="", label="Model (optional, summary only)")
        chunks = gr.Slider(1, 8, value=4, step=1, label="Chunks (summary only)")

    run = gr.Button("Run", variant="primary")

    with gr.Tabs():
        with gr.Tab("JSON Output"):
            out_json = gr.JSON(label="Response")
        with gr.Tab("Text View"):
            out_text = gr.Textbox(label="Text", lines=22)

    run.click(
        fn=call_api,
        inputs=[mode, pdf, model, chunks],
        outputs=[out_json, out_text],
    )

if __name__ == "__main__":
    demo.launch(server_name="127.0.0.1", server_port=7860, share=True)