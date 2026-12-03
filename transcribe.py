"""Transcribe a local audio file with AssemblyAI.

CLI:   uv run transcribe.py <audio_path> [--langs en,hi] [--speakers N] [--out transcripts]
Library: from transcribe import transcribe
"""
import argparse, json, os, sys, time
from pathlib import Path
from typing import Callable, Optional

import requests
from dotenv import load_dotenv

BASE = "https://api.assemblyai.com"
MODELS = ["assemblyai-stt-3-7", "universal-2"]  # primary + fallback
ROOT = Path(__file__).parent


class TranscriptionError(RuntimeError):
    pass


def ts(ms: int) -> str:
    s = ms // 1000
    return f"{s // 3600:02d}:{s % 3600 // 60:02d}:{s % 60:02d}"


def get_api_key() -> Optional[str]:
    load_dotenv(ROOT / ".env", override=True)
    return os.getenv("ASSEMBLYAI_API_KEY") or None


def _upload(path: Path, headers: dict) -> str:
    def chunks(f, size=5 * 1024 * 1024):
        while data := f.read(size):
            yield data
    with path.open("rb") as f:
        r = requests.post(f"{BASE}/v2/upload", headers=headers, data=chunks(f), timeout=600)
    if not r.ok:
        raise TranscriptionError(f"Upload failed {r.status_code}: {r.text}")
    return r.json()["upload_url"]


def transcribe(*args, **kwargs) -> dict:
    """Upload, transcribe and save .txt/.srt/.json. Returns summary with output paths."""
    try:
        return _transcribe(*args, **kwargs)
    except requests.RequestException as e:
        raise TranscriptionError(f"Network error talking to AssemblyAI: {e}") from e


def _transcribe(
    audio: Path,
    out_dir: Path = ROOT / "transcripts",
    langs: Optional[list[str]] = None,
    speakers: Optional[int] = None,
    on_status: Callable[[str], None] = print,
) -> dict:
    key = get_api_key()
    if not key:
        raise TranscriptionError("ASSEMBLYAI_API_KEY missing in .env")
    headers = {"authorization": key}
    audio = Path(audio).expanduser()
    out_dir = Path(out_dir); out_dir.mkdir(parents=True, exist_ok=True)

    on_status(f"Uploading {audio.name} ({audio.stat().st_size / 1e6:.0f} MB)")
    url = _upload(audio, headers)

    body = {"audio_url": url, "speech_models": MODELS, "speaker_labels": True,
            "punctuate": True, "format_text": True}
    if langs:
        body["language_codes"] = langs
    else:
        body["language_detection"] = True
    if speakers:
        body["speakers_expected"] = speakers

    r = requests.post(f"{BASE}/v2/transcript", headers=headers, json=body, timeout=60)
    if r.status_code != 200:
        raise TranscriptionError(f"Submit failed {r.status_code}: {r.text}")
    tid = r.json()["id"]
    on_status("Queued")

    while True:
        t = requests.get(f"{BASE}/v2/transcript/{tid}", headers=headers, timeout=60).json()
        if t["status"] == "completed":
            break
        if t["status"] == "error":
            raise TranscriptionError(f"Transcription error: {t.get('error')}")
        on_status(t["status"].capitalize())
        time.sleep(10)

    stem = out_dir / audio.stem
    stem.with_suffix(".json").write_text(json.dumps(t, ensure_ascii=False, indent=2), encoding="utf-8")
    lines = [f"[{ts(u['start'])}] Speaker {u['speaker']}: {u['text']}" for u in (t.get("utterances") or [])]
    text = "\n\n".join(lines) or t.get("text") or ""
    stem.with_suffix(".txt").write_text(text, encoding="utf-8")
    srt = requests.get(f"{BASE}/v2/transcript/{tid}/srt", headers=headers, timeout=60)
    if srt.ok:
        stem.with_suffix(".srt").write_text(srt.text, encoding="utf-8")

    summary = {
        "id": tid,
        "model": t.get("speech_model_used") or t.get("speech_model"),
        "language": t.get("language_code"),
        "duration": ts(int((t.get("audio_duration") or 0) * 1000)),
        "speakers": len({u["speaker"] for u in (t.get("utterances") or [])}),
        "files": {ext: str(stem.with_suffix(f".{ext}")) for ext in ("txt", "srt", "json")
                  if stem.with_suffix(f".{ext}").exists()},
        "text": text,
    }
    on_status("Done")
    return summary


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("audio")
    ap.add_argument("--langs", help="restrict code-switching, e.g. en,hi (default: auto-detect)")
    ap.add_argument("--speakers", type=int, help="expected number of speakers")
    ap.add_argument("--out", default=str(ROOT / "transcripts"))
    ap.add_argument("--json", action="store_true", help="print a JSON summary to stdout (status goes to stderr)")
    a = ap.parse_args()
    log = (lambda m: print(m, file=sys.stderr, flush=True)) if a.json else print
    try:
        s = transcribe(Path(a.audio), Path(a.out), a.langs.split(",") if a.langs else None, a.speakers, on_status=log)
    except TranscriptionError as e:
        if a.json:
            print(json.dumps({"error": str(e)})); sys.exit(1)
        sys.exit(str(e))
    if a.json:
        s.pop("text"); print(json.dumps(s, ensure_ascii=False, indent=2)); return
    print(f"\nModel: {s['model']}, language: {s['language']}, duration: {s['duration']}")
    print("Saved: " + ", ".join(s["files"].values()))


if __name__ == "__main__":
    main()
