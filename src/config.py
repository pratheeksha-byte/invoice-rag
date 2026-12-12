import os
from pathlib import Path

from dotenv import load_dotenv

load_dotenv()

ROOT = Path(__file__).resolve().parent.parent
RAW_DIR = ROOT / "data" / "raw"
DB_DIR = ROOT / "data" / "chroma"
CHUNKS_PATH = ROOT / "data" / "chunks.jsonl"
COLLECTION = "client_docs"

TOP_K = int(os.getenv("TOP_K", "5"))

# Which LLM writes the final answer: "anthropic", "gemini" or "ollama" (free, local)
LLM_PROVIDER = os.getenv("LLM_PROVIDER", "gemini").strip().lower()

# Anthropic (Claude)
MODEL = os.getenv("CLAUDE_MODEL", "claude-sonnet-5-5")

# Google Gemini (free tier available through Google AI Studio)
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "")
GEMINI_MODEL = os.getenv("GEMINI_MODEL", "gemini-3.8-flash")

# Ollama (runs on your own computer, no key, data never leaves your machine)
OLLAMA_URL = os.getenv("OLLAMA_URL", "http://localhost:11434")
OLLAMA_MODEL = os.getenv("OLLAMA_MODEL", "llama3.2")
