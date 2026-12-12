"""Evaluation harness: measures retrieval hit rate, answer accuracy, and abstention.

Run:  python -m eval.run_eval
Writes a markdown table to eval/results.md - paste it into your README.
"""
import json
from pathlib import Path

from src.rag import RAG

HERE = Path(__file__).parent


def norm(s):
    return s.lower().replace(",", "")


def main():
    questions = json.loads((HERE / "questions.json").read_text(encoding="utf-8"))
    rag = RAG()
    rows = []
    hits = correct = abstain_ok = n_answerable = n_unanswerable = 0

    for item in questions:
        out = rag.ask(item["q"])
        retrieved = {s["source"] for s in out["sources"]}
        if item.get("unanswerable"):
            n_unanswerable += 1
            ok = out["abstained"]
            abstain_ok += ok
            rows.append((item["q"], "n/a", "n/a", "PASS" if ok else "FAIL (should abstain)"))
        else:
            n_answerable += 1
            hit = item["expected_source"] in retrieved
            ans = norm(out["answer"])
            ok = any(norm(k) in ans for k in item["keywords"])
            hits += hit
            correct += ok
            rows.append((item["q"], "yes" if hit else "NO", "yes" if ok else "NO",
                         "PASS" if (hit and ok) else "FAIL"))

    lines = [
        "| Question | Retrieved right doc | Answer correct | Result |",
        "|---|---|---|---|",
    ]
    lines += [f"| {q} | {h} | {c} | {r} |" for q, h, c, r in rows]
    lines += [
        "",
        f"- Retrieval hit rate: {hits}/{n_answerable}",
        f"- Answer accuracy: {correct}/{n_answerable}",
        f"- Correct abstentions (unanswerable questions): {abstain_ok}/{n_unanswerable}",
    ]
    report = "\n".join(lines)
    (HERE / "results.md").write_text(report, encoding="utf-8")
    print(report)


if __name__ == "__main__":
    main()
