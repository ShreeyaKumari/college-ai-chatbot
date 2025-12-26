from fastapi.middleware.cors import CORSMiddleware
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import requests
import json
from pathlib import Path

# =========================
# CONFIG
# =========================

GEMINI_API_KEY = "AIzaSyAUXowWJPIg_L7Lz7yI0cdYGgJrWNgo6X0"

GEMINI_URL = (
    "https://generativelanguage.googleapis.com/v1/models/"
    "gemini-2.5-flash-lite:generateContent"
)

HEADERS = {"Content-Type": "application/json"}

COLLEGE_DATA_FILE = Path("college_data.txt")
WEBSITE_DATA_FILE = Path("college_website_data.txt")


# =========================
# APP
# =========================

app = FastAPI()
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],   # allow all for demo
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class ChatRequest(BaseModel):
    question: str

def load_college_data() -> str:
    if not COLLEGE_DATA_FILE.exists():
        return ""
    return COLLEGE_DATA_FILE.read_text(encoding="utf-8")

def load_website_data() -> str:
    if not WEBSITE_DATA_FILE.exists():
        return ""
    return WEBSITE_DATA_FILE.read_text(encoding="utf-8")


@app.get("/")
def root():
    return {"status": "College-only chatbot running"}

@app.post("/chat")
def chat(request: ChatRequest):
    try:
        college_data = load_college_data()
        website_data = load_website_data()
        combined_data = f"""
        --- COLLEGE MANUAL / TEACHER DATA ---
        {college_data}

        --- OFFICIAL COLLEGE WEBSITE DATA ---
        {website_data}
        """

        if not college_data.strip():
            return {"answer": "College data not available."}

        prompt = f"""
You are an official college assistant.

STRICT RULES:
1. Answer ONLY using the information provided below.
2. If the answer is NOT present in the information, reply exactly:
   "Information not available"

COLLEGE INFORMATION:
{combined_data}


STUDENT QUESTION:
{request.question}
"""

        payload = {
            "contents": [
                {
                    "parts": [
                        {"text": prompt}
                    ]
                }
            ]
        }

        response = requests.post(
            f"{GEMINI_URL}?key={GEMINI_API_KEY}",
            headers=HEADERS,
            data=json.dumps(payload),
            timeout=30
        )

        if response.status_code != 200:
            raise HTTPException(
                status_code=500,
                detail=f"Gemini API error: {response.text}"
            )

        data = response.json()

        answer = data["candidates"][0]["content"]["parts"][0]["text"]
        return {"answer": answer}

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
    
from fastapi import UploadFile, File

@app.post("/teacher/upload")
def upload_info(file: UploadFile = File(...)):
    try:
        content = file.file.read().decode("utf-8")

        with open("college_data.txt", "a", encoding="utf-8") as f:
            f.write("\n\n")
            f.write(content)

        return {"status": "Information uploaded successfully"}

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

