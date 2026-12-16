# ReconcileIQ

Financial reconciliation SaaS for accountants, accounting firms, SMEs and finance teams.

## Current engineering preview
- Next.js web interface in `apps/web`.
- FastAPI API in `apps/api`.
- Decimal-based deterministic matching core.
- Product requirements, architecture and backlog in `docs/`.
- GitHub Actions test workflow in `.github/workflows/ci.yml`.

## Run locally

### API
```bash
cd apps/api
python -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
uvicorn app.main:app --reload
pytest -q
```

### Web
In another terminal:
```bash
cd apps/web
npm install
npm run dev
```
Open http://localhost:3000. The preview expects the API at http://localhost:8000. Change the API base URL in the interface if needed.

## Important limitations
This is an early development preview, not a production financial SaaS. Authentication, tenant isolation/RLS, private file uploads, persistent customer data, GL workflow, audit/approval workflow, billing, security review and production deployment are not yet implemented. Do not upload live customer financial data.

## Principles
Accuracy first. Security always. Human review for ambiguous matches. AI must never calculate balances or post accounting adjustments.
