"""Local web UI: upload audio, transcribe with AssemblyAI, download results.

Run: uv run app.py   (opens http://127.0.0.1:8510)
"""
import shutil, threading, uuid, webbrowser
from pathlib import Path
from typing import Optional

import uvicorn
from fastapi import FastAPI, File, Form, HTTPException, UploadFile
from fastapi.responses import FileResponse
from pydantic import BaseModel

from transcribe import ROOT, TranscriptionError, get_api_key, transcribe

HOST, PORT = "127.0.0.1", 8510
UPLOADS = ROOT / "uploads"
OUT = ROOT / "transcripts"

app = FastAPI(title="AssemblyAI Transcriber")
jobs: dict[str, dict] = {}


def _run(job_id: str, path: Path, langs: Optional[list[str]], speakers: Optional[int]) -> None:
    job = jobs[job_id]
    try:
        job["result"] = transcribe(path, OUT, langs, speakers, on_status=lambda s: job.update(status=s))
        job["state"] = "done"
    except Exception as e:  # surface any failure to the UI
        job.update(state="error", status=str(e))
    finally:
        shutil.rmtree(path.parent, ignore_errors=True)


@app.get("/")
def index():
    return FileResponse(ROOT / "static" / "index.html")


@app.get("/api/config")
def config():
    return {"has_key": bool(get_api_key())}


class Key(BaseModel):
    key: str


@app.post("/api/key")
def set_key(k: Key):
    if not k.key.strip():
        raise HTTPException(400, "Empty key")
    (ROOT / ".env").write_text(f"ASSEMBLYAI_API_KEY={k.key.strip()}\n")
    return {"ok": True}


@app.post("/api/jobs")
async def create_job(file: UploadFile = File(...), langs: str = Form(""), speakers: str = Form("")):
    if not get_api_key():
        raise HTTPException(400, "Add your AssemblyAI API key first")
    job_id = uuid.uuid4().hex[:12]
    dest = UPLOADS / job_id / Path(file.filename or "audio").name
    dest.parent.mkdir(parents=True, exist_ok=True)
    with dest.open("wb") as f:
        shutil.copyfileobj(file.file, f)
    lang_list = [l.strip() for l in langs.split(",") if l.strip()] or None
    n = int(speakers) if speakers.strip().isdigit() else None
    jobs[job_id] = {"id": job_id, "name": dest.name, "state": "running", "status": "Starting", "result": None}
    threading.Thread(target=_run, args=(job_id, dest, lang_list, n), daemon=True).start()
    return {"id": job_id}


@app.get("/api/jobs/{job_id}")
def job_status(job_id: str):
    if job_id not in jobs:
        raise HTTPException(404, "Unknown job")
    return jobs[job_id]


@app.get("/api/jobs/{job_id}/download/{ext}")
def download(job_id: str, ext: str):
    job = jobs.get(job_id)
    path = (job or {}).get("result", {}) and job["result"]["files"].get(ext)
    if not path:
        raise HTTPException(404, "Not available")
    return FileResponse(path, filename=Path(path).name)


if __name__ == "__main__":
    threading.Timer(1.0, lambda: webbrowser.open(f"http://{HOST}:{PORT}")).start()
    uvicorn.run(app, host=HOST, port=PORT, log_level="warning")
