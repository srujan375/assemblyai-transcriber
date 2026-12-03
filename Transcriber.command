#!/bin/bash
# macOS: double-click to open the Transcriber in your browser.
# First run installs uv (which brings its own Python) - nothing else needed.
cd "$(dirname "$0")"
export PATH="$HOME/.local/bin:/opt/homebrew/bin:/usr/local/bin:$PATH"

if ! command -v uv >/dev/null 2>&1; then
  echo "First run: installing the Python runtime (one time, about a minute)..."
  curl -LsSf https://astral.sh/uv/install.sh | sh || { echo "Install failed. Check your internet connection."; read -n 1 -s -r -p "Press any key to close"; exit 1; }
  export PATH="$HOME/.local/bin:$PATH"
fi

echo "Starting Transcriber... your browser will open at http://127.0.0.1:8510"
echo "Keep this window open while you use it. Close it to stop."
uv run --quiet app.py
