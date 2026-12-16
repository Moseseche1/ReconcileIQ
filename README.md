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


## Supabase development setup

The application uses Supabase Auth, PostgreSQL Row Level Security, and a private Storage bucket.
Copy `apps/web/.env.example` to `apps/web/.env.local`. Set `SUPABASE_URL`,
`NEXT_PUBLIC_SUPABASE_URL`, `NEXT_PUBLIC_SUPABASE_PUBLISHABLE_KEY`, and
`NEXT_PUBLIC_RECONCILEIQ_API_URL` in the appropriate web/API environment.
The publishable key is intended for browser use; never put a Supabase secret or
service-role key in frontend code or commit one to Git.

For the API, set `SUPABASE_URL` and `CORS_ORIGINS`, then install the API with
`pip install -e ".[dev]"`. The API verifies Supabase access tokens against the
project JWKS endpoint. The import preview currently accepts CSV and XLSX files
up to 20 MB and processes at most 500 valid rows per source file per run.
Legacy XLS files are not supported by this preview parser.

The private `reconcileiq-private` Storage bucket stores files under
`<organization UUID>/<run UUID>/<source side>/...`. Do not make this bucket public.
