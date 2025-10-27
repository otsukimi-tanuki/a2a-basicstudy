from fastapi import FastAPI, UploadFile, File, Form
from pydantic import BaseModel
import requests
from datetime import datetime
import io
from pdfminer.high_level import extract_text
import re

# ---- Agent URLs ----
SUMMARIZER_URL = "http://localhost:8001/summarize"
TRANSLATOR_URL = "http://localhost:8002/translate"
BOX_URL        = "http://localhost:8003/upload"

app = FastAPI(title="Orchestrator Agent")

# ---- Schemas ----
class OrchestratorRequest(BaseModel):
    text: str

class OrchestratorResponse(BaseModel):
    summary: str
    translated: str
    box: dict

@app.get("/agent_info")
def agent_info():
    return {
        "role": "Orchestrator Agent",
        "abilities": [
            "PDFテキスト抽出(pdfminer.six)",
            "Summarizer/Translator/Box の連携",
            "時刻付きファイル名の生成"
        ],
        "endpoints": ["/process", "/process_pdf"]
    }

# ✅ pdfminerでPDF本文抽出（日本語対応）
def extract_text_from_pdf_bytes(pdf_bytes: bytes) -> str:
    return extract_text(io.BytesIO(pdf_bytes))

# ✅ 文字クリーニング（制御文字などを削除）
def clean_text(text: str) -> str:
    text = re.sub(r"[\x00-\x1F\x7F]", "", text)
    text = re.sub(r"\s+", " ", text)
    return text.strip()

# ✅ JSONテキスト用パイプライン（curl用）
@app.post("/process", response_model=OrchestratorResponse)
def process(req: OrchestratorRequest):
    print("[Orchestrator] Start workflow (raw text)")

    summary = requests.post(SUMMARIZER_URL, json={"task": "summarize", "input_text": req.text}, timeout=120).json()
    translated = requests.post(TRANSLATOR_URL, json={"task": "translate", "input_text": summary["result"]}, timeout=120).json()

    ts = datetime.now().strftime("%Y%m%d_%H%M%S")
    fname = f"{ts}_report.txt"
    box = requests.post(BOX_URL, json={"task": "upload", "filename": fname, "file_text": translated["result"]}, timeout=120).json()

    print("[Orchestrator] All Done")
    return {"summary": summary["result"], "translated": translated["result"], "box": box}

# ✅ PDFパイプライン（GUI用）
@app.post("/process_pdf", response_model=OrchestratorResponse)
async def process_pdf(file: UploadFile = File(...), note: str = Form(default="")):
    print("[Orchestrator] Start workflow (PDF)")

    # PDF抽出
    pdf_bytes = await file.read()
    raw_text = extract_text_from_pdf_bytes(pdf_bytes)
    cleaned_text = clean_text(raw_text)

    print("=== PDF RAW TEXT (after cleaning) ===")
    print(cleaned_text[:300], "... (trimmed)")  # ログ確認用
    print("=== END RAW ===")

    if not cleaned_text:
        return {"summary": "", "translated": "", "box": {"error": "empty pdf text", "detail": "No readable text"}}

    # 任意メモを前につける
    if note:
        cleaned_text = f"[NOTE]\n{note}\n\n{cleaned_text}"

    # ---- Summarize → Translate → Box ----
    summary = requests.post(SUMMARIZER_URL, json={"task": "summarize", "input_text": cleaned_text}, timeout=120).json()
    translated = requests.post(TRANSLATOR_URL, json={"task": "translate", "input_text": summary["result"]}, timeout=120).json()

    ts = datetime.now().strftime("%Y%m%d_%H%M%S")
    fname = f"{ts}_report.txt"
    box = requests.post(BOX_URL, json={"task": "upload", "filename": fname, "file_text": translated["result"]}, timeout=120).json()

    print("[Orchestrator] All Done (PDF)")
    return {"summary": summary["result"], "translated": translated["result"], "box": box}
