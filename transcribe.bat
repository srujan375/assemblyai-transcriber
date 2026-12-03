@echo off
REM Windows launcher: drag an audio file onto this file, or double-click and paste a path.
setlocal
cd /d "%~dp0"

set "AUDIO=%~1"
if "%AUDIO%"=="" set /p "AUDIO=Drag an audio file here (or paste its path) and press Enter: "
set "AUDIO=%AUDIO:"=%"
if not exist "%AUDIO%" (
  echo File not found: %AUDIO%
  pause
  exit /b 1
)

if not exist ".env" (
  set /p "KEY=Enter your AssemblyAI API key: "
  call echo ASSEMBLYAI_API_KEY=%%KEY%%> .env
)

set "PY=python"
where py >nul 2>nul && set "PY=py -3"

where uv >nul 2>nul
if %errorlevel%==0 (
  uv run transcribe.py "%AUDIO%"
) else (
  if not exist ".venv\Scripts\python.exe" (
    %PY% -m venv .venv || (echo Python 3.10+ is required: https://www.python.org/downloads/ & pause & exit /b 1)
    ".venv\Scripts\python.exe" -m pip install -q requests python-dotenv
  )
  ".venv\Scripts\python.exe" transcribe.py "%AUDIO%"
)

echo.
pause
