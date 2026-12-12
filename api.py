"""Step 4: a tiny web API + the React demo page.

Run:  uvicorn src.api:app --reload      then open http://localhost:8000
"""
from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

from .config import ROOT
from .rag import RAG

app = FastAPI(title="Client Docs Q&A")
_rag = None


class Question(BaseModel):
    question: str


@app.post("/ask")
def ask(q: Question):
    global _rag
    if _rag is None:
        _rag = RAG()
    return _rag.ask(q.question)


app.mount("/", StaticFiles(directory=ROOT / "frontend", html=True), name="ui")
