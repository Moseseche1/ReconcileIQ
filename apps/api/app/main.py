import os
from fastapi import FastAPI, HTTPException, UploadFile, File, Form
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from .reconcile import Entry, reconcile\nfrom .imports import parse_import, MAX_BYTES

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

@app.post("/v1/import/preview")
async def import_preview(file: UploadFile = File(...), source_side: str = Form(...)):
    """Development preview only. Production uploads must go through authenticated storage."""
    if source_side not in {"bank", "ledger", "general_ledger"}:
        raise HTTPException(status_code=422, detail="source_side must be bank, ledger or general_ledger")
    content = await file.read(MAX_BYTES + 1)
    if len(content) > MAX_BYTES:
        raise HTTPException(status_code=413, detail="File exceeds the 20 MB limit")
    try:
        result = parse_import(file.filename or "upload.csv", content)
        return {"source_side": source_side, **result}
    except (ValueError, UnicodeDecodeError) as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
