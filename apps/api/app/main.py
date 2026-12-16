import os
from fastapi import FastAPI, HTTPException, UploadFile, File, Form, Depends
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
import jwt
from jwt import PyJWKClient
from functools import lru_cache
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from .reconcile import Entry, reconcile
from .imports import parse_import, MAX_BYTES

app = FastAPI(title="ReconcileIQ API", version="0.1.0",
              description="Supabase-authenticated reconciliation and import preview API.")
origins = [x.strip() for x in os.getenv("CORS_ORIGINS", "http://localhost:3000").split(",") if x.strip()]
app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_origin_regex=r"https://reconcileiq(?:-[a-z0-9-]+)?-moseseche1\.vercel\.app",
    allow_credentials=True,
    allow_methods=["GET", "POST", "OPTIONS"],
    allow_headers=["Content-Type", "Authorization"],
)

bearer = HTTPBearer(auto_error=False)

@lru_cache(maxsize=4)
def jwks_client(url: str) -> PyJWKClient:
    return PyJWKClient(f"{url.rstrip('/')}/auth/v1/.well-known/jwks.json")

def require_user(credentials: HTTPAuthorizationCredentials | None = Depends(bearer)) -> dict:
    supabase_url = os.getenv("SUPABASE_URL")
    if not supabase_url:
        raise HTTPException(status_code=503, detail="SUPABASE_URL is not configured")
    if credentials is None or credentials.scheme.lower() != "bearer":
        raise HTTPException(status_code=401, detail="A valid Supabase access token is required")
    try:
        signing_key = jwks_client(supabase_url).get_signing_key_from_jwt(credentials.credentials)
        return jwt.decode(credentials.credentials, signing_key.key,
                          algorithms=[signing_key.algorithm_name],
                          audience="authenticated",
                          issuer=f"{supabase_url.rstrip('/')}/auth/v1",
                          options={"require": ["exp", "iat", "sub"]})
    except Exception as exc:
        raise HTTPException(status_code=401, detail="Invalid or expired access token") from exc

class ReconcileRequest(BaseModel):
    bank: list[dict] = Field(default_factory=list)
    ledger: list[dict] = Field(default_factory=list)

@app.get("/health")
def health():
    return {"status": "ok", "service": "reconcileiq-api"}

@app.post("/v1/reconcile/bank-ledger")
def bank_ledger(payload: ReconcileRequest, _claims: dict = Depends(require_user)):
    try:
        bank = [Entry.from_dict(row) for row in payload.bank]
        ledger = [Entry.from_dict(row) for row in payload.ledger]
        return reconcile(bank, ledger)
    except (ValueError, KeyError) as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc

@app.post("/v1/import/preview")
async def import_preview(file: UploadFile = File(...), source_side: str = Form(...), _claims: dict = Depends(require_user)):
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
