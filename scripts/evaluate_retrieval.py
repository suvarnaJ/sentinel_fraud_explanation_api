import json
from pathlib import Path
import asyncio
from app.services.qdrant_service import retrieve_policy_chunks

ROOT = Path(__file__).resolve().parents[1]
QUESTIONS = json.loads((ROOT / "data/retrieval_questions.json").read_text())


async def evaluate():
    rows = []
    hits = 0
    for item in QUESTIONS:
        # The query adapter accepts a transaction-like dictionary. For retrieval QA,
        # map each question to a query string in qdrant_service in your project version.
        # This starter evaluates using the same configured collection and records evidence.
        try:
            chunks = await retrieve_policy_chunks({"payment_mode": item["question"]}, top_k=5)
            retrieved = [c.get("document_id") for c in chunks]
            hit = item["expected_document_id"] in retrieved
            hits += int(hit)
            rows.append({
                "question": item["question"],
                "expected_document_id": item["expected_document_id"],
                "retrieved_document_ids": retrieved,
                "hit_at_5": hit
            })
        except Exception as exc:
            rows.append({
                "question": item["question"],
                "expected_document_id": item["expected_document_id"],
                "error": str(exc),
                "hit_at_5": False
            })
    report = {
        "metric": "Hit@5",
        "hits": hits,
        "total": len(QUESTIONS),
        "hit_at_5": hits / len(QUESTIONS) if QUESTIONS else 0,
        "results": rows
    }
    out = ROOT / "outputs/retrieval_evaluation.json"
    out.parent.mkdir(exist_ok=True)
    out.write_text(json.dumps(report, indent=2))
    print(f"Hit@5: {report['hit_at_5']:.2%} ({hits}/{len(QUESTIONS)})")
    print(f"Saved report to {out}")


if __name__ == "__main__":
    asyncio.run(evaluate())
