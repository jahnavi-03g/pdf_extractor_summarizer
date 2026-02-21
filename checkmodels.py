from dotenv import load_dotenv
import os

import google.generativeai as genai

load_dotenv()

api_key = os.getenv("GEMINI_API_KEY")
if not api_key:
    raise SystemExit("Missing GEMINI_API_KEY in .env")

genai.configure(api_key=api_key)

print("Listing models available to this API key...\n")

try:
    for m in genai.list_models():
        # show only models that support generateContent
        supported = getattr(m, "supported_generation_methods", []) or []
        if "generateContent" in supported:
            print(f"{m.name:40s}  methods={supported}")
except Exception as e:
    print("Error while listing models:", type(e).__name__, e)