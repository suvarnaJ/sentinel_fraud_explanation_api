import requests

BASE_URL = "http://127.0.0.1:8000"

def test_explanation():
    response = requests.post(
        f"{BASE_URL}/explain",
        json={"transaction_id": "TX98231"}
    )

    assert response.status_code == 200

    result = response.json()

    assert "risk_summary" in result
    assert "reason_codes" in result
    assert "recommended_action" in result
    assert "policy_citations" in result
















    