# ReconcileIQ — Product Requirements

## Product
Secure, auditable SaaS for accountants, firms, SMEs and finance teams. It reconciles bank statements to cashbooks/ledgers and GL accounts to supporting schedules.

## Roles
Owner, administrator, accountant/preparer, reviewer/approver, read-only viewer.

## MVP workflow
1. Create workspace and reconciliation session.
2. Upload CSV/XLSX sources and map columns.
3. Preview, validate and normalize while retaining original rows.
4. Run deterministic matching.
5. Review exact matches, suggestions and exceptions separately.
6. Accept/reject suggestions, manually link entries and add notes.
7. Validate balances and export an auditable report.

## Matching policy
Exact reference+amount and unique exact date+amount can be deterministic candidates. Fuzzy descriptions, date windows, partial, one-to-many and many-to-one matches require review. Ambiguous matches are never auto-approved. No journal entries are posted by the MVP.

## Non-functional requirements
Decimal arithmetic; explicit currency and debit/credit semantics; tenant isolation; private files; immutable imports; idempotent runs; audit trail; role-based access; data export, retention and deletion.

## Out of scope initially
Direct bank connections, autonomous journal posting, tax advice, arbitrary PDF OCR and AI-generated financial facts.

## Acceptance criteria
Reproducible labelled test results; no incorrect auto-match in controlled tests; every unmatched row visible; balance checks; actor/timestamp audit history; cross-tenant access tests pass before production.