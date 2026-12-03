"""Transcribe a local audio file with AssemblyAI.

Usage: uv run transcribe.py <audio_path> [--langs en,hi,mr] [--speakers N] [--out transcripts]
"""
import argparse, json, os, sys, time
from pathlib import Path

import requests
from dotenv import load_dotenv

BASE = "https://api.assemblyai.com"
MODELS = ["assemblyai-stt-3-7", "universal-2"]  # primary + fallback


def ts(ms: int) -> str:
    s = ms // 1000
    return f"{s // 3600:02d}:{s % 3600 // 60:02d}:{s % 60:02d}"


def upload(path: Path, headers: dict) -> str:
    def chunks(f, size=5 * 1024 * 1024):
        while data := f.read(size):
            yield data
    with path.open("rb") as f:
        r = requests.post(f"{BASE}/v2/upload", headers=headers, data=chunks(f), timeout=600)
    r.raise_for_status()
    return r.json()["upload_url"]


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("audio")
    ap.add_argument("--langs", help="restrict code-switching, e.g. en,hi (default: auto-detect)")
    ap.add_argument("--speakers", type=int, help="expected number of speakers")
    ap.add_argument("--out", default="transcripts")
    a = ap.parse_args()

    load_dotenv(Path(__file__).parent / ".env")
    key = os.getenv("ASSEMBLYAI_API_KEY") or sys.exit("ASSEMBLYAI_API_KEY missing in .env")
    headers = {"authorization": key}
    audio = Path(a.audio).expanduser()
    out = Path(a.out); out.mkdir(parents=True, exist_ok=True)

    print(f"Uploading {audio.name} ({audio.stat().st_size / 1e6:.0f} MB)...")
    url = upload(audio, headers)

    body = {"audio_url": url, "speech_models": MODELS, "speaker_labels": True, "punctuate": True, "format_text": True}
    if a.langs:
        body["language_codes"] = a.langs.split(",")
    else:
        body["language_detection"] = True
    if a.speakers:
        body["speakers_expected"] = a.speakers

    r = requests.post(f"{BASE}/v2/transcript", headers=headers, json=body, timeout=60)
    if r.status_code != 200:
        sys.exit(f"Submit failed {r.status_code}: {r.text}")
    tid = r.json()["id"]
    print(f"Job {tid} queued. Polling...")

    while True:
        t = requests.get(f"{BASE}/v2/transcript/{tid}", headers=headers, timeout=60).json()
        if t["status"] == "completed":
            break
        if t["status"] == "error":
            sys.exit(f"Transcription error: {t.get('error')}")
        print(f"  status: {t['status']}", flush=True)
        time.sleep(15)

    stem = out / audio.stem
    stem.with_suffix(".json").write_text(json.dumps(t, ensure_ascii=False, indent=2))
    lines = [f"[{ts(u['start'])}] Speaker {u['speaker']}: {u['text']}" for u in (t.get("utterances") or [])]
    stem.with_suffix(".txt").write_text("\n\n".join(lines) or t["text"], encoding="utf-8")
    srt = requests.get(f"{BASE}/v2/transcript/{tid}/srt", headers=headers, timeout=60)
    if srt.ok:
        stem.with_suffix(".srt").write_text(srt.text, encoding="utf-8")

    print(f"\nDone. Model: {t.get('speech_model_used') or t.get('speech_model')}, "
          f"language: {t.get('language_code')}, duration: {ts(int((t.get('audio_duration') or 0) * 1000))}")
    print(f"Saved: {stem}.txt / .srt / .json")


if __name__ == "__main__":
    main()
