# assemblyai-transcriber

Transcribe local audio with AssemblyAI. Uses `assemblyai-stt-3-7` (native code-switching, e.g. Hinglish) with `universal-2` as fallback, plus speaker labels.

## Setup
`.env` holds `ASSEMBLYAI_API_KEY` (git-ignored; see `.env.example`).

## Run
```
uv run transcribe.py ~/Downloads/24.mp3                 # auto-detect languages
uv run transcribe.py file.mp3 --langs en,hi --speakers 2   # constrain languages / speakers
```
Or use a launcher:
- **macOS:** double-click `transcribe_24.command`
- **Windows:** drag an audio file onto `transcribe.bat`, or double-click it and paste the file path. It asks for your API key on first run if `.env` is missing, and uses `uv` if installed, otherwise Python 3.10+ in a local `.venv`.

Outputs in `transcripts/`: `.txt` (timestamped, by speaker), `.srt`, `.json` (full API response).
