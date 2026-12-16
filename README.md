# ReconcileIQ

Financial reconciliation SaaS for accountants, accounting firms, SMEs and finance teams.

## Implemented development foundation
- Supabase email/password authentication for the Next.js app.
- Organization workspaces with owner, admin, accountant, reviewer and viewer roles.
- PostgreSQL Row Level Security across every public application table.
- Private Supabase Storage bucket for bank and ledger imports, scoped by organization.
- Deterministic bank-to-ledger matching: exact reference/amount first, then unique date/amount.
- CSV and XLSX import validation with row-level errors and a 500-valid-row processing cap per source file.
- Persisted reconciliation runs, imported rows, match links and unmatched exceptions.
- General-ledger account and debit/credit entry capture.
- Approval requests with reviewer-role checks and database-stamped decisions.
- Append-only audit events for reconciliation, ledger, approval and report changes.
- Private CSV report exports with signed download URLs.
- FastAPI JWT verification against the Supabase project JWKS endpoint.
- CI jobs for API tests and Next.js production builds.

## Run locally

### 1. Supabase
The Supabase project is already provisioned. Copy apps/web/.env.example to apps/web/.env.local.
For the API, copy apps/api/.env.example to apps/api/.env or export those variables in your shell.
Add http://localhost:3000/auth/callback to Supabase Auth's allowed redirect URLs. Add the deployed app callback URL when production is configured.

### 2. API
```bash
cd apps/api
python -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
uvicorn app.main:app --reload
pytest -q
```

### 3. Web
```bash
cd apps/web
npm install
npm run dev
```
Open http://localhost:3000, create an account, confirm your email, then create an organization workspace. The reconciliation import page expects the API at http://localhost:8000.

## Important limitations
This is a functional development foundation, not yet a production financial SaaS. The parser accepts CSV and XLSX (not legacy XLS), up to 20 MB and 500 valid rows per source file per run. General-ledger capture is an account/entry register, not yet a complete double-entry journal, period close or trial-balance engine. CSV reporting is implemented; XLSX/PDF templates and scheduled reports are not. Production deployment, API hosting, billing, advanced invitation management, independent security review, backup/restore testing and pilot onboarding remain outstanding.

Do not upload live customer financial data until production hosting, authentication settings, security review and recovery procedures are completed.

## Security principles
- Keep the reconcileiq-private Storage bucket private.
- The browser may use only the Supabase publishable key.
- Never expose a Supabase secret or service-role key in frontend code or browser environment variables.
- Organization access is enforced in PostgreSQL RLS, not only by UI filtering.
- Ambiguous matches remain unmatched for human review.
- The system does not use AI to invent balances or post accounting adjustments.


## Vercel preview deployment
The web app is configured as a Vercel project with the monorepo root set to `apps/web`. Preview and development environments use the Supabase project URL and browser publishable key. Production environment variables and production deployment remain intentionally unset until the API service is hosted and end-to-end checks pass.


## API deployment
The FastAPI service has a Vercel ASGI entrypoint at `apps/api/index.py` and runtime dependencies in `apps/api/requirements.txt`. It verifies Supabase access tokens through the project's JWKS endpoint and restricts browser origins with `CORS_ORIGINS`. The API deployment does not use a Supabase service-role key.
