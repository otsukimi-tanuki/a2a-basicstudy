from fastapi import FastAPI
from pydantic import BaseModel
import os
import openai
from dotenv import load_dotenv
load_dotenv()

# ---- Settings ----
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
if not OPENAI_API_KEY:
    raise RuntimeError("OPENAI_API_KEY is not set")
openai.api_key = OPENAI_API_KEY

app = FastAPI(title="Summarizer Agent")

# ---- Schemas ----
class InteractionRequest(BaseModel):
    task: str
    input_text: str

class InteractionResponse(BaseModel):
    status: str
    result: str

# ---- AgentCard ----
@app.get("/agent_info")
def agent_info():
    return {
        "role": "Summarizer Agent",
        "abilities": ["日本語文書を簡潔に要約"],
        "input": {"task": "summarize", "input_text": "日本語テキスト"},
        "output": {"status": "success", "result": "日本語要約テキスト"}
    }

# ---- Summarize ----
@app.post("/summarize", response_model=InteractionResponse)
def summarize(req: InteractionRequest):
    print("[Summarizer] Received request")

    prompt = (
        "以下の日本語文書を、箇条書き1〜3項目で簡潔に要約してください。"
        "専門用語は維持しつつ、冗長表現は避けてください。\n\n"
        f"{req.input_text}"
    )

    try:
        completion = openai.ChatCompletion.create(
            model="gpt-4",
            messages=[
                {"role": "system", "content": "あなたは有能な日本語要約アシスタントです。"},
                {"role": "user", "content": prompt}
            ],
            temperature=0.2,
        )
        summary = completion.choices[0].message.content.strip()
        print("[Summarizer] Summary Done")
        return {"status": "success", "result": summary}
    except Exception as e:
        print(f"[Summarizer][ERROR] {e}")
        return {"status": "error", "result": f"Summarizer failed: {e}"}
