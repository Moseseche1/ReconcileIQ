# ReconcileIQ database migration recovery

## Why this work exists

The Supabase project `qfoxsvlwrcvfxkgmhupl` (ReconcileIQ, `eu-west-1`) is active and already has nine recorded migrations. The GitHub repository's `main` branch currently has no `supabase/` directory or migration files. This means the live database has migration history that is not represented in Git. Do not create a guessed replacement schema or push a new baseline over the live database.

## Verified remote migration inventory

The Supabase migration-history listing returned these versions and names, in order:

| Version | Migration |
| --- | --- |
| `20261216131613` | `initial_tenant_foundation` |
| `20261216131624` | `reconciliation_and_ledger_core` |
| `20261216131629` | `approvals_audit_reporting` |
| `20261216131636` | `tenant_rls_and_permissions` |
| `20261216131640` | `append_only_audit_triggers` |
| `20261216131744` | `private_reconciliation_upload_bucket` |
| `20261216131758` | `reconciliation_import_metadata` |
| `20261216132015` | `enforce_tenant_safe_match_links_and_approval_stamps` |
| `20261216132129` | `optimise_tenant_write_policies` |

The live `public` schema currently exposes ten application tables: `organizations`, `organization_memberships`, `reconciliation_runs`, `reconciliation_items`, `gl_accounts`, `gl_entries`, `approvals`, `audit_events`, `report_exports`, and `reconciliation_imports`. RLS is enabled on all ten tables in the inspected schema.

## Safe recovery procedure

Run this from a trusted developer workstation with the Supabase CLI and Docker-compatible runtime installed. Do not put database passwords, access tokens, or service-role keys in GitHub.

1. Check the installed CLI version and help before using commands:
   ```bash
   supabase --version
   supabase migration fetch --help
   ```
2. Initialize Supabase project configuration if it is not already present:
   ```bash
   supabase init
   ```
3. Authenticate and link the existing ReconcileIQ project:
   ```bash
   supabase login
   supabase link --project-ref qfoxsvlwrcvfxkgmhupl
   ```
   Supply the database password only through the interactive CLI prompt or a secure environment variable; never commit it.
4. Fetch the migration SQL files from the existing remote migration-history table:
   ```bash
   supabase migration fetch
   ```
   This is the important recovery step: it retrieves the historical migration files instead of inventing SQL from the current table list.
5. Compare local and remote history:
   ```bash
   supabase migration list
   ```
   Confirm all nine versions above are represented locally and match the remote history. Do not use `migration repair` unless the comparison proves a history discrepancy and the actual database state has been independently checked.
6. Inspect every fetched SQL file, especially RLS policies, triggers, grants, storage policies, and functions. Do not include production customer data in seed files.
7. Start the local Supabase stack and verify the recovered chain on a clean local database:
   ```bash
   supabase start
   supabase db reset
   ```
   This reset is for the local database only. Never run `supabase db reset --linked` against the live project.
8. Commit the fetched historical SQL, `supabase/config.toml`, and this runbook in a follow-up PR. Regenerate database types after the local schema has been rebuilt and compare them with the app's current usage.

## Guardrails

- Do not run `supabase db push` until local and remote migration histories have been reconciled and a dry run has been reviewed.
- Do not apply a new DDL migration to production as part of this recovery. The immediate goal is source-control recovery, not schema alteration.
- Do not mark existing migrations applied or reverted just to silence a mismatch.
- Do not copy production rows, user information, or credentials into Git.
- Keep all application tables protected by RLS; review each policy against organization membership and role requirements.
- After recovery, all future schema changes must be introduced as reviewed, timestamped migration files and tested locally before deployment.

## Current database checks and follow-up

At the time of inspection, Supabase reported the ReconcileIQ project as `ACTIVE_HEALTHY`. The project linter reported leaked-password protection disabled and 16 foreign keys without covering indexes. These are follow-up security/performance tasks; they are not reasons to rewrite the migration history. Review the Supabase Auth password-security setting and evaluate indexes against actual query patterns before adding them.

## Documentation

- [Supabase local development workflow](https://supabase.com/docs/guides/local-development/cli-workflows)
- [Supabase migration fetch CLI reference](https://supabase.com/docs/reference/cli/supabase-migration-fetch)
- [Supabase migration list CLI reference](https://supabase.com/docs/reference/cli/supabase-migration-list)
- [Supabase database migration guide](https://supabase.com/docs/guides/deployment/database-migrations)
