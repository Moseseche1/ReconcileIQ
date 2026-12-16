from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)


def test_health_is_public():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"


def test_reconciliation_requires_supabase_access_token(monkeypatch):
    monkeypatch.setenv("SUPABASE_URL", "https://example.supabase.co")
    response = client.post("/v1/reconcile/bank-ledger", json={"bank": [], "ledger": []})
    assert response.status_code == 401


def test_import_preview_requires_supabase_access_token(monkeypatch):
    monkeypatch.setenv("SUPABASE_URL", "https://example.supabase.co")
    response = client.post(
        "/v1/import/preview",
        data={"source_side": "bank"},
        files={"file": ("bank.csv", b"Date,Amount\n2026-12-01,10\n", "text/csv")},
    )
    assert response.status_code == 401
