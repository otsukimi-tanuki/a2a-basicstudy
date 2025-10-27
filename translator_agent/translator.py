from fastapi import FastAPI
from pydantic import BaseModel
import os
import openai
from dotenv import load_dotenv
load_dotenv()

OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
if not OPENAI_API_KEY:
    raise RuntimeError("OPENAI_API_KEY is not set")
openai.api_key = OPENAI_API_KEY

app = FastAPI(title="Translator Agent")

class InteractionRequest(BaseModel):
    task: str
    input_text: str

class InteractionResponse(BaseModel):
    status: str
    result: str

@app.get("/agent_info")
def agent_info():
    return {
        "role": "Translator Agent",
        "abilities": ["日本語の要約を英語に翻訳（中立で読みやすいビジネス調）"],
        "input": {"task": "translate", "input_text": "日本語要約"},
        "output": {"status": "success", "result": "English report text"}
    }

@app.post("/translate", response_model=InteractionResponse)
def translate(req: InteractionRequest):
    print("[Translator] Received request")

    prompt = (
        "Translate the following Japanese summary into clear, concise business English. "
        "Preserve key terms and bullet structure where appropriate.\n\n"
        f"{req.input_text}"
    )

    try:
        completion = openai.ChatCompletion.create(
            model="gpt-4",
            messages=[
                {"role": "system", "content": "You are a precise Japanese-to-English business translator."},
                {"role": "user", "content": prompt}
            ],
            temperature=0.2,
        )
        translated = completion.choices[0].message.content.strip()
        print("[Translator] Translation Done")
        return {"status": "success", "result": translated}
    except Exception as e:
        print(f"[Translator][ERROR] {e}")
        return {"status": "error", "result": f"Translator failed: {e}"}
