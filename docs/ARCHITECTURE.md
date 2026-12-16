# Technical Architecture

## Services
- Next.js/TypeScript web client.
- FastAPI API and orchestration layer.
- Pure Python deterministic reconciliation domain package.
- PostgreSQL/Supabase for organizations, memberships, imports, transactions, sessions, matches, exceptions and audit events.
- Private object storage for source files and reports.

## Processing boundaries
1. Ingestion: size/type validation, safe parsing and row validation.
2. Normalization: canonical dates, Decimal amounts, currency, direction, reference and description; preserve raw source rows.
3. Matching: deterministic candidate generation and classification.
4. Review: human decisions, notes and approvals.
5. Reporting: totals, matches, exceptions, balance checks and audit trail.

## Core entities
organizations, memberships, clients, financial_accounts, reconciliation_sessions, uploaded_files, import_rows, normalized_transactions, match_groups, match_items, exceptions, investigation_notes, approvals, audit_events, subscriptions. Tenant-owned rows carry organization_id.

## Security
TLS; secrets server-side only; Supabase service-role key never in browser; RLS on every tenant table; private storage and short-lived signed URLs; audit writes and exports; strict upload limits and content validation; backup/restore tests; retention/deletion controls. Verify tenant membership server-side; never trust client-supplied organization IDs.

## AI boundary
AI may summarize computed exceptions grounded in transaction IDs. It may not calculate balances, create transactions, approve matches, post journals or override deterministic outputs.

## Deployment
Vercel web, managed Python API host, Supabase database/auth/storage. Separate development, staging and production. CI runs tests, lint/typecheck, dependency scans and migration checks.