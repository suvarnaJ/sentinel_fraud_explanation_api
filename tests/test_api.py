from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)


def test_health():
    response = client.get("/")
    assert response.status_code == 200
    assert response.json()["status"] == "healthy"


def test_explain_demo_transaction():
    response = client.post("/explain", json={"transaction_id": "TX98231"})
    assert response.status_code == 200
    body = response.json()
    assert body["transaction_id"] == "TX98231"
    assert body["recommended_action"] in {"ALLOW", "REVIEW", "BLOCK"}
    assert "risk_summary" in body
    assert "reason_codes" in body
    assert "policy_citations" in body


def test_unknown_demo_transaction():
    response = client.post("/explain", json={"transaction_id": "NOT_FOUND"})
    assert response.status_code == 404
