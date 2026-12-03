@echo off
REM Windows: double-click to open the Transcriber in your browser.
REM First run installs uv (which brings its own Python) - nothing else needed.
setlocal
cd /d "%~dp0"
set "PATH=%USERPROFILE%\.local\bin;%PATH%"

where uv >nul 2>nul
if not %errorlevel%==0 (
  echo First run: installing the Python runtime ^(one time, about a minute^)...
  powershell -NoProfile -ExecutionPolicy Bypass -Command "irm https://astral.sh/uv/install.ps1 | iex"
  set "PATH=%USERPROFILE%\.local\bin;%PATH%"
)
where uv >nul 2>nul
if not %errorlevel%==0 (
  echo Install failed. Check your internet connection.
  pause
  exit /b 1
)

echo Starting Transcriber... your browser will open at http://127.0.0.1:8510
echo Keep this window open while you use it. Close it to stop.
uv run --quiet app.py
pause
