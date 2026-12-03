# assemblyai-transcriber

Transcribe local audio/video with AssemblyAI: `assemblyai-stt-3-7` (native code-switching, e.g. Hinglish) with `universal-2` as fallback, plus speaker labels.

## Quick start (no coding needed)
1. On the GitHub page click **Code → Download ZIP**, then unzip it (or use the zip you were sent).
2. Double-click **`Transcriber.command`** (Mac) or **`Transcriber.bat`** (Windows).
   - Mac: if it says it's from an unidentified developer, right-click it → **Open** → **Open**.
   - Windows: if SmartScreen appears, click **More info → Run anyway**.
3. The first run installs what it needs (about a minute). Your browser then opens the Transcriber.
4. Paste your AssemblyAI API key once (get one at assemblyai.com), drop in an audio or video file, and download the transcript.

Keep the black window open while you use it; close it to stop.

---

Three ways to use it: a **web UI**, a **CLI**, and an **MCP server** for Claude.

## Setup
- Python 3.10+; [`uv`](https://docs.astral.sh/uv/) recommended.
- API key: `.env` with `ASSEMBLYAI_API_KEY=...` (see `.env.example`). The web UI asks for it on first run if missing. `.env` is git-ignored.

## 1. Web UI
Double-click **`Transcriber.command`** (macOS) or **`Transcriber.bat`** (Windows), or run `uv run app.py`.
Opens http://127.0.0.1:8510 — drop a file, optionally set languages (`en,hi`) and speaker count, then download `.txt` / `.srt` / `.json`.

## 2. CLI
```
uv run transcribe.py ~/Downloads/meeting.mp3
uv run transcribe.py file.mp3 --langs en,hi --speakers 2
uv run transcribe.py file.mp3 --json        # JSON summary on stdout, progress on stderr
```

## 3. Claude (MCP server)
Tools: `transcribe_audio(path, languages?, speakers?, include_text?)` and `list_transcripts()`.

- **Claude Code, inside this repo:** picked up automatically from `.mcp.json` (approve it when prompted).
- **Claude Code, anywhere:**
  `claude mcp add transcriber -- uv run --directory /path/to/assemblyai-transcriber mcp_server.py`
- **Claude desktop app:** add to its MCP config:
  ```json
  { "mcpServers": { "transcriber": { "command": "uv", "args": ["run", "--directory", "/path/to/assemblyai-transcriber", "mcp_server.py"] } } }
  ```
Then ask Claude e.g. *"Transcribe ~/Downloads/call.m4a and summarise it."* `CLAUDE.md` tells a Claude session how to use the repo.

## Output
`transcripts/<name>.txt` (`[hh:mm:ss] Speaker A: ...`), `.srt`, `.json` (full API response). Roughly 3–6 min per hour of audio.
