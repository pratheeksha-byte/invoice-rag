@echo off
REM One-click runner for Windows.
REM   run.bat          = set up (first time), index documents, start the web app
REM   run.bat ingest   = re-index documents after you add or change files in data\raw
REM   run.bat eval     = run the evaluation and write eval\results.md
setlocal
cd /d "%~dp0"

set MODE=%1
if "%MODE%"=="" set MODE=serve

where py >nul 2>nul
if %errorlevel%==0 (set PY=py -3) else (set PY=python)

if not exist .venv (
  echo Creating virtual environment...
  %PY% -m venv .venv
  if errorlevel 1 goto :fail
)
call .venv\Scripts\activate.bat

if not exist .venv\.installed2 (
  echo Installing packages. The first run takes a few minutes...
  pip install -r requirements.txt
  if errorlevel 1 goto :fail
  echo done> .venv\.installed2
)

if not exist .env copy .env.example .env >nul

set PROVIDER=gemini
for /f "tokens=1,* delims==" %%a in ('findstr /b /c:"LLM_PROVIDER=" .env') do set PROVIDER=%%b

if /i "%PROVIDER%"=="anthropic" findstr /c:"ANTHROPIC_API_KEY=your-key-here" .env >nul && goto :needkey
if /i "%PROVIDER%"=="gemini" findstr /c:"GEMINI_API_KEY=your-gemini-key" .env >nul && goto :needkey
echo Using LLM provider: %PROVIDER%

if /i "%MODE%"=="ingest" (
  python -m src.ingest
  goto :end
)

if not exist data\chunks.jsonl (
  echo Indexing documents...
  python -m src.ingest
  if errorlevel 1 goto :fail
)

if /i "%MODE%"=="eval" (
  python -m eval.run_eval
  goto :end
)

echo.
echo Open http://localhost:8000 in your browser. Press Ctrl+C to stop.
python -m uvicorn src.api:app --port 8000
goto :end

:needkey
echo.
echo Your .env file still has a placeholder key for the provider "%PROVIDER%".
echo Put your real key in .env and save it, or set LLM_PROVIDER=ollama to run free and local.
echo Then run run.bat again.
notepad .env
goto :end

:fail
echo.
echo Something failed. Read the message above.

:end
pause
