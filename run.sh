#!/usr/bin/env bash
# One-click runner for Mac/Linux.
#   ./run.sh          = set up (first time), index documents, start the web app
#   ./run.sh ingest   = re-index documents after you add or change files in data/raw
#   ./run.sh eval     = run the evaluation and write eval/results.md
set -e
cd "$(dirname "$0")"
MODE="${1:-serve}"

[ -d .venv ] || python3 -m venv .venv
source .venv/bin/activate

if [ ! -f .venv/.installed2 ]; then
  echo "Installing packages. The first run takes a few minutes..."
  pip install -r requirements.txt
  touch .venv/.installed2
fi

[ -f .env ] || cp .env.example .env

PROVIDER=$(grep -E '^LLM_PROVIDER=' .env | cut -d= -f2 | tr -d '[:space:]' || true)
PROVIDER=${PROVIDER:-gemini}
if [ "$PROVIDER" = "anthropic" ] && grep -q "ANTHROPIC_API_KEY=your-key-here" .env; then
  echo "Put your real ANTHROPIC_API_KEY in .env, or set LLM_PROVIDER=ollama for free local use. Then run ./run.sh again."
  exit 1
fi
if [ "$PROVIDER" = "gemini" ] && grep -q "GEMINI_API_KEY=your-gemini-key" .env; then
  echo "Put your real GEMINI_API_KEY in .env, or set LLM_PROVIDER=ollama for free local use. Then run ./run.sh again."
  exit 1
fi
echo "Using LLM provider: $PROVIDER"

if [ "$MODE" = "ingest" ]; then
  python -m src.ingest
  exit 0
fi

[ -f data/chunks.jsonl ] || python -m src.ingest

case "$MODE" in
  eval) python -m eval.run_eval ;;
  *)    echo "Open http://localhost:8000 in your browser. Press Ctrl+C to stop."
        python -m uvicorn src.api:app --port 8000 ;;
esac
