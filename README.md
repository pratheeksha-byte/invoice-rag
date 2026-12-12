# Client Docs Q&A (Messy-data RAG)

> **Live demo:** _add link here_ · **Demo video:** _add link here_

A question-answering assistant for a (mock) client, **Acme Retail Pvt Ltd**, whose finance team wastes time hunting through invoices, vendor contracts, ledgers and forwarded emails. Ask a question in plain English, get a short answer with the exact source passages. If the documents don't contain the answer, it says so instead of guessing.

## Client brief (mock)
- **Problem:** Accounts staff search many files by hand to answer simple questions (totals, payment terms, penalties, what is overdue).
- **Data:** Invoices, a supply contract, a ledger CSV, forwarded emails, scanned PDFs, duplicates with messy names.
- **Success criteria:** Correct answers with citations; refuses when unsure; usable by non-technical staff.

## Architecture
```
data/raw  ->  ingest.py  ->  chunks + vector DB (ChromaDB)
                                     |
question -> hybrid search (BM25 keywords + vectors, merged with RRF)
                                     |
                      Claude answers ONLY from retrieved passages, with [citations]
                                     |
                      FastAPI /ask  ->  React demo page
```

## Choose your LLM (no paid key required)
Set `LLM_PROVIDER` in `.env`:
- `gemini` (default): free tier through Google AI Studio. Put the key in `GEMINI_API_KEY`.
- `ollama`: free, runs on your computer, no data leaves your machine. Install from ollama.com, run `ollama pull llama3.2`.
- `anthropic`: Claude, paid API key in `ANTHROPIC_API_KEY` (also `pip install anthropic`).

Retrieval and embeddings run locally in every mode. Run the eval with each provider and compare the results in the table below: it shows how model choice affects accuracy.

## Quick start (easiest)
Needs Python 3.10 to 3.12 installed.
- **Windows:** double-click `run.bat` (or run it in a terminal). First run: it sets everything up and opens `.env` so you can paste your `GEMINI_API_KEY`. Save, then run `run.bat` again.
- **Mac/Linux:** `chmod +x run.sh && ./run.sh`
- Then open http://localhost:8000
- `run.bat ingest` / `./run.sh ingest` re-indexes after you add files to `data/raw`
- `run.bat eval` / `./run.sh eval` runs the evaluation

## How to run (manual steps)
```bash
python -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env          # then put your GEMINI_API_KEY inside
python -m src.ingest          # reads data/raw, prints an ingestion report
uvicorn src.api:app --reload  # open http://localhost:8000
python -m eval.run_eval       # runs the evaluation, writes eval/results.md
```

## What makes it handle messy data
- Skips **duplicate** files by content hash
- Keeps CSV rows and invoice lines together when chunking
- Optional **OCR fallback** for scanned PDFs (see `requirements.txt`)
- **Hybrid search**: keyword matching catches invoice numbers like `INV-1042`, vectors catch meaning
- **Abstains** with a fixed phrase when evidence is missing

## Evaluation
_Paste the table from `eval/results.md` here after running the eval._

| Metric | Result |
|---|---|
| Retrieval hit rate | x/y |
| Answer accuracy | x/y |
| Correct abstentions | x/y |

## What I changed after "client feedback"
_Fill this in as you test (see `docs/edge_cases.md`). Example: "Finance said answers were too long, so I limited answers to short and precise."_

## Known limits and next steps
- Add a cross-encoder reranker (hook marked in `src/retriever.py`)
- Add an LLM-as-judge faithfulness score to the eval
- Larger, more realistic document set
