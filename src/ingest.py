"""Step 1: turn a folder of messy client files into searchable chunks.

Run:  python -m src.ingest
Handles: PDF (with optional OCR fallback), TXT/MD, CSV, duplicate files.
"""
import csv
import hashlib
import json
import re

import chromadb

from .config import CHUNKS_PATH, COLLECTION, DB_DIR, RAW_DIR

SUPPORTED = {".pdf", ".txt", ".md", ".csv"}


def ocr_pdf_page(path, page_no):
    """Optional OCR for scanned pages. Needs pytesseract + pdf2image installed."""
    try:
        from pdf2image import convert_from_path
        import pytesseract
    except ImportError:
        return ""
    imgs = convert_from_path(str(path), first_page=page_no, last_page=page_no, dpi=200)
    return pytesseract.image_to_string(imgs[0]) if imgs else ""


def extract(path):
    """Return a list of (page_number, text) for a file."""
    suffix = path.suffix.lower()
    if suffix == ".pdf":
        from pypdf import PdfReader

        pages = []
        for i, page in enumerate(PdfReader(str(path)).pages, start=1):
            text = (page.extract_text() or "").strip()
            if not text:
                text = ocr_pdf_page(path, i).strip()
            pages.append((i, text))
        return pages
    if suffix == ".csv":
        with open(path, newline="", encoding="utf-8", errors="ignore") as f:
            rows = [
                " | ".join(f"{k}: {v}" for k, v in row.items())
                for row in csv.DictReader(f)
            ]
        return [(1, "\n".join(rows))]
    return [(1, path.read_text(encoding="utf-8", errors="ignore"))]


def normalize(text):
    text = text.replace(" ", " ")
    text = re.sub(r"[ \t]+", " ", text)
    return text.strip()


def chunk_text(text, max_chars=700, overlap=1):
    """Line-based chunking: keeps invoice lines/table rows together."""
    lines = [l.strip() for l in text.splitlines() if l.strip()]
    chunks, cur, size = [], [], 0
    for line in lines:
        if size + len(line) > max_chars and cur:
            chunks.append("\n".join(cur))
            cur = cur[-overlap:] if overlap else []
            size = sum(len(l) for l in cur)
        cur.append(line)
        size += len(line)
    if cur:
        chunks.append("\n".join(cur))
    return chunks


def main():
    files = sorted(p for p in RAW_DIR.rglob("*") if p.suffix.lower() in SUPPORTED)
    seen, chunks, report = set(), [], []

    for path in files:
        pages = [(n, normalize(t)) for n, t in extract(path)]
        full = "\n".join(t for _, t in pages)
        if not full.strip():
            report.append((path.name, "SKIPPED: no text found (scanned? enable OCR)"))
            continue
        digest = hashlib.sha256(full.lower().encode()).hexdigest()
        if digest in seen:
            report.append((path.name, "SKIPPED: duplicate content"))
            continue
        seen.add(digest)
        n_chunks = 0
        for page_no, text in pages:
            for i, c in enumerate(chunk_text(text)):
                chunks.append(
                    {"id": f"{path.stem}-p{page_no}-c{i}", "source": path.name,
                     "page": page_no, "text": c}
                )
                n_chunks += 1
        report.append((path.name, f"OK: {n_chunks} chunk(s)"))

    CHUNKS_PATH.parent.mkdir(parents=True, exist_ok=True)
    with open(CHUNKS_PATH, "w", encoding="utf-8") as f:
        for c in chunks:
            f.write(json.dumps(c, ensure_ascii=False) + "\n")

    client = chromadb.PersistentClient(path=str(DB_DIR))
    try:
        client.delete_collection(COLLECTION)
    except Exception:
        pass
    col = client.create_collection(COLLECTION)
    for i in range(0, len(chunks), 100):
        batch = chunks[i : i + 100]
        col.add(
            ids=[c["id"] for c in batch],
            documents=[f"{c['source']}\n{c['text']}" for c in batch],
            metadatas=[{"source": c["source"], "page": c["page"]} for c in batch],
        )

    print("Ingestion report")
    for name, status in report:
        print(f"  {name:55s} {status}")
    print(f"Total chunks indexed: {len(chunks)}")


if __name__ == "__main__":
    main()
