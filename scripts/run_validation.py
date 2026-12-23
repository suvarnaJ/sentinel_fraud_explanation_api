import json
from pathlib import Path
import httpx

ROOT = Path(__file__).resolve().parents[1]
CASES = json.loads((ROOT / "data/validation_cases.json").read_text())
OUTPUT = ROOT / "outputs/validation_responses.json"


def main():
    results = []
    with httpx.Client(base_url="http://127.0.0.1:8000", timeout=60) as client:
        for case in CASES:
            response = client.post("/explain", json={"transaction_id": case["transaction_id"]})
            item = {
                "transaction_id": case["transaction_id"],
                "expected_label_for_offline_evaluation_only": case["expected_label"],
                "http_status": response.status_code,
                "response": response.json() if response.content else None
            }
            results.append(item)
    OUTPUT.parent.mkdir(exist_ok=True)
    OUTPUT.write_text(json.dumps(results, indent=2))
    print(f"Saved {len(results)} responses to {OUTPUT}")


if __name__ == "__main__":
    main()
