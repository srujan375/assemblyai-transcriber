#!/bin/bash
# Double-click to transcribe ~/Downloads/24.mp3
cd "$(dirname "$0")"
command -v uv >/dev/null || { for b in /opt/homebrew/bin "$HOME/.local/bin" "$HOME/.cargo/bin" /usr/local/bin; do [ -x "$b/uv" ] && export PATH="$b:$PATH"; done; }
if command -v uv >/dev/null; then uv run transcribe.py "$HOME/Downloads/24.mp3"
else python3 -m venv .venv && .venv/bin/pip install -q requests python-dotenv && .venv/bin/python transcribe.py "$HOME/Downloads/24.mp3"; fi
echo; read -n 1 -s -r -p "Press any key to close"
