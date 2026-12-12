"""Step 4: a tiny web API + the React demo page.

Run:  uvicorn src.api:app --reload      then open http://localhost:8000
"""
import logging

from fastapi import FastAPI, HTTPException
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

from .config import ROOT
from .errors import explain
from .rag import RAG

log = logging.getLogger("uvicorn.error")
app = FastAPI(title="Client Docs Q&A")
_rag = None


class Question(BaseModel):
    question: str


@app.post("/ask")
def ask(q: Question):
    global _rag
    try:
        if _rag is None:
            _rag = RAG()
        return _rag.ask(q.question)
    except Exception as e:
        log.exception("Failed to answer question")  # full details stay in the terminal
        status, message = explain(e)
        raise HTTPException(status_code=status, detail=message)


app.mount("/", StaticFiles(directory=ROOT / "frontend", html=True), name="ui")
