from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
from .reconcile import Entry, reconcile

app = FastAPI(title="ReconcileIQ API", version="0.1.0",
              description="Demo API; production authentication is not configured yet.")

class ReconcileRequest(BaseModel):
    bank: list[dict] = Field(default_factory=list)
    ledger: list[dict] = Field(default_factory=list)

@app.get("/health")
def health():
    return {"status": "ok", "service": "reconcileiq-api"}

@app.post("/v1/reconcile/bank-ledger")
def bank_ledger(payload: ReconcileRequest):
    try:
        bank = [Entry.from_dict(row) for row in payload.bank]
        ledger = [Entry.from_dict(row) for row in payload.ledger]
        return reconcile(bank, ledger)
    except (ValueError, KeyError) as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
