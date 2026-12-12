"""Step 3: answer questions using ONLY the retrieved chunks, with citations."""
from .llm import generate
from .retriever import HybridRetriever

NO_ANSWER = "I don't know based on the provided documents."

SYSTEM = f"""You answer questions about a company's business documents (invoices, contracts, ledgers, emails).
Rules:
1. Use ONLY the numbered context passages provided. Never use outside knowledge.
2. Cite the passages you used like [1] or [2][3] right after each claim.
3. If the context does not clearly contain the answer, reply with exactly: {NO_ANSWER}
4. Keep answers short and precise. Quote amounts, dates and invoice numbers exactly as written.
5. If passages conflict (e.g. ledger vs email), say so and cite both."""


class RAG:
    def __init__(self):
        self.retriever = HybridRetriever()

    def ask(self, question):
        hits = self.retriever.search(question)
        context = "\n\n".join(
            f"[{i}] (source: {h['source']}, page {h['page']})\n{h['text']}"
            for i, h in enumerate(hits, start=1)
        )
        answer = generate(SYSTEM, f"Context:\n{context}\n\nQuestion: {question}")
        return {
            "answer": answer,
            "abstained": answer.startswith(NO_ANSWER),
            "sources": [
                {"n": i, "source": h["source"], "page": h["page"], "text": h["text"]}
                for i, h in enumerate(hits, start=1)
            ],
        }
