import os
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from .reconcile import Entry, reconcile

app = FastAPI(title="ReconcileIQ API", version="0.1.0",
              description="Demo API; production authentication is not configured yet.")
origins = os.getenv("CORS_ORIGINS", "http://localhost:3000").split(",")
app.add_middleware(CORSMiddleware, allow_origins=[x.strip() for x in origins],
                   allow_credentials=True, allow_methods=["GET", "POST"],
                   allow_headers=["Content-Type", "Authorization"])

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
