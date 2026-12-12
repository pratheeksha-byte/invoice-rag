"""Step 2: hybrid search = keyword (BM25) + meaning (vectors), merged with RRF."""
import json
import re

import chromadb
from rank_bm25 import BM25Okapi

from .config import CHUNKS_PATH, COLLECTION, DB_DIR, TOP_K


def tokenize(s):
    return re.findall(r"\w+", s.lower())


class HybridRetriever:
    def __init__(self):
        lines = CHUNKS_PATH.read_text(encoding="utf-8").splitlines()
        self.chunks = [json.loads(l) for l in lines if l.strip()]
        self.by_id = {c["id"]: c for c in self.chunks}
        self.bm25 = BM25Okapi([tokenize(c["source"] + " " + c["text"]) for c in self.chunks])
        self.col = chromadb.PersistentClient(path=str(DB_DIR)).get_collection(COLLECTION)

    def search(self, query, k=TOP_K):
        n = min(20, len(self.chunks))
        scores = self.bm25.get_scores(tokenize(query))
        order = sorted(range(len(self.chunks)), key=lambda i: -scores[i])[:n]
        bm25_ids = [self.chunks[i]["id"] for i in order if scores[i] > 0]
        vec_ids = self.col.query(query_texts=[query], n_results=n)["ids"][0]

        # Reciprocal Rank Fusion: reward chunks that rank well in either list
        fused = {}
        for ranking in (bm25_ids, vec_ids):
            for rank, cid in enumerate(ranking):
                fused[cid] = fused.get(cid, 0) + 1 / (60 + rank + 1)
        top = sorted(fused.items(), key=lambda x: -x[1])[:k]
        return [{**self.by_id[cid], "score": round(s, 4)} for cid, s in top]

    # TODO (day 2): add a reranker here (e.g. a cross-encoder) to reorder `top`.
