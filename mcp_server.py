"""MCP server exposing the transcriber as tools for Claude (Claude Code, Claude desktop).

Run (stdio): uv run --directory <repo> mcp_server.py
"""
import sys
from pathlib import Path
from typing import Optional

from mcp.server.fastmcp import FastMCP

from transcribe import ROOT, TranscriptionError, transcribe

OUT = ROOT / "transcripts"
MAX_TEXT = 100_000  # chars returned inline; full text is always on disk

mcp = FastMCP("assemblyai-transcriber")


def _log(msg: str) -> None:
    print(msg, file=sys.stderr, flush=True)  # stdout is the MCP channel


@mcp.tool()
def transcribe_audio(
    path: str,
    languages: Optional[list[str]] = None,
    speakers: Optional[int] = None,
    include_text: bool = True,
) -> dict:
    """Transcribe a local audio/video file with AssemblyAI (speaker labels, code-switching e.g. Hindi/English).

    Args:
        path: Absolute path to the audio or video file on this machine.
        languages: Optional ISO codes to restrict code-switching, e.g. ["en", "hi"]. Default auto-detects.
        speakers: Optional expected number of speakers.
        include_text: Return the timestamped, speaker-labelled transcript inline (capped at 100k chars).

    Returns metadata (language, duration, speakers, model) and paths to the saved .txt/.srt/.json.
    Takes roughly 3-6 minutes per hour of audio.
    """
    audio = Path(path).expanduser()
    if not audio.is_file():
        return {"error": f"File not found: {audio}"}
    try:
        s = transcribe(audio, OUT, languages, speakers, on_status=_log)
    except TranscriptionError as e:
        return {"error": str(e)}
    text = s.pop("text")
    if include_text:
        s["text"] = text[:MAX_TEXT]
        s["truncated"] = len(text) > MAX_TEXT
    return s


@mcp.tool()
def list_transcripts() -> list[dict]:
    """List transcripts saved in the transcripts folder, newest first, with their file paths."""
    files = sorted(OUT.glob("*.txt"), key=lambda p: p.stat().st_mtime, reverse=True) if OUT.exists() else []
    return [{"name": p.stem, "txt": str(p), "srt": str(p.with_suffix(".srt")) if p.with_suffix(".srt").exists() else None,
             "bytes": p.stat().st_size} for p in files]


if __name__ == "__main__":
    mcp.run()
