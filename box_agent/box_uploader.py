from fastapi import FastAPI
from pydantic import BaseModel
import os
import json
import requests
from dotenv import load_dotenv
load_dotenv()

BOX_ACCESS_TOKEN = os.getenv("BOX_ACCESS_TOKEN")
if not BOX_ACCESS_TOKEN:
    raise RuntimeError("BOX_ACCESS_TOKEN is not set")

BOX_PARENT_FOLDER_ID = os.getenv("BOX_PARENT_FOLDER_ID", "0")  # 既定はルート

app = FastAPI(title="Box Upload Agent")

class UploadRequest(BaseModel):
    task: str
    filename: str
    file_text: str

class UploadResponse(BaseModel):
    status: str
    result: dict

@app.get("/agent_info")
def agent_info():
    return {
        "role": "Box Upload Agent",
        "abilities": ["テキストをBoxに新規ファイルとしてアップロード"],
        "env": ["BOX_ACCESS_TOKEN", "BOX_PARENT_FOLDER_ID(任意)"],
        "input": {"task": "upload", "filename": "YYYYMMDD_HHMMSS_report.txt", "file_text": "English report"},
        "output": {"status": "success", "result": {"entries": "... Box API response ..."}}
    }

@app.post("/upload", response_model=UploadResponse)
def upload(req: UploadRequest):
    print("[BoxUploader] Received request")

    headers = {
        "Authorization": f"Bearer {BOX_ACCESS_TOKEN}"
    }

    upload_url = "https://upload.box.com/api/2.0/files/content"

    attributes = {
        "name": req.filename,
        "parent": {"id": BOX_PARENT_FOLDER_ID}
    }

    files = {
        "attributes": (None, json.dumps(attributes), "application/json"),
        "file": (req.filename, req.file_text.encode("utf-8"), "text/plain"),
    }

    try:
        res = requests.post(upload_url, headers=headers, files=files, timeout=60)
        res.raise_for_status()
        print("[BoxUploader] Upload Done")
        return {"status": "success", "result": res.json()}
    except requests.RequestException as e:
        print(f"[BoxUploader][ERROR] {e} | Response: {getattr(e, 'response', None)}")
        return {"status": 'error', "result": {"message": str(e), "body": getattr(e.response, 'text', '')}}
