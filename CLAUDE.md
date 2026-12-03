# assemblyai-transcriber

Transcribes local audio/video with AssemblyAI (`assemblyai-stt-3-7`, fallback `universal-2`), with speaker labels and code-switching (e.g. Hindi/English).

## How to use it as Claude
- Preferred: the `transcriber` MCP server (`.mcp.json`) → tools `transcribe_audio(path, languages?, speakers?, include_text?)` and `list_transcripts()`.
- Or the CLI: `uv run transcribe.py <file> --json` → JSON summary on stdout, progress on stderr.
- Outputs land in `transcripts/<name>.txt|.srt|.json`. The `.txt` is `[hh:mm:ss] Speaker X: text`.
- A job takes ~3-6 min per hour of audio. The API key is read from `.env` (`ASSEMBLYAI_API_KEY`); never print or commit it.
- Needs network access to api.assemblyai.com (a sandboxed cloud session may not have it).

## Layout
- `transcribe.py` – core `transcribe()` + CLI
- `app.py` + `static/index.html` – local web UI on http://127.0.0.1:8510
- `mcp_server.py` – MCP stdio server
