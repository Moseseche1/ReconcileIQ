# Implementation Backlog

## Foundation
- [x] Product requirements and architecture baseline
- [x] FastAPI scaffold and deterministic matching core
- [x] Initial unit tests
- [ ] CI workflow and dependency lock

## Next milestones
1. CSV/XLSX ingestion, column mapping, preview, row validation and import idempotency.
2. Bank reconciliation sessions, GL-to-support schedule balance/movement workflow.
3. Supabase Auth, organizations, memberships, migrations, RLS and private storage.
4. Exception queues, manual matches, notes, approvals and audit history.
5. Next.js dashboard, upload wizard, results workspace and exports.
6. Tenant isolation, accuracy, backup/restore and security testing before pilot.

## Release gate
Do not deploy with real financial data until authentication, RLS, private storage, audit logging, backups and security tests pass. No automatic accounting adjustments in MVP.