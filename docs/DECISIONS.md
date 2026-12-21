# Technical decisions — Daftar small-store accounting

## D-001 — The status numbers are a file written by CI

**Chosen:** `scripts/status_report.py` reads the pytest junit file, `coverage.json` and the load
result and writes `status.json`; CI commits it back to `main` with `[skip ci]`.
**Rejected:** numbers typed into the page.
**Why:** a number a person can type drifts from the truth.
**Cost:** the workflow needs write permission to push the file back.

## D-002 — Health asks the database

**Chosen:** `/api/health` runs a real query and reports it in `checks`.
**Rejected:** a static `{"ok": true}`.
**Why:** a process that is up while the database is down is not healthy.

## D-003 — Error tracking is internal

**Chosen:** the browser posts uncaught errors to `/api/errors`; the row keeps message, stack, url,
user agent and request id; the status page shows the 24-hour count.
**Rejected:** a third-party error service.
**Why:** the same information at this scale, no account, no data leaving the deployment.

## D-004 — The audit log is a table

**Chosen:** every write (a manual journal entry) writes a row in `audit_log`.
**Rejected:** a line in stdout.
**Why:** a row can be filtered and kept; a log line is gone when the instance recycles.

## D-005 — Rate limits come from the environment

**Chosen:** the write limit and its window are environment variables.
**Rejected:** constants in the code.
**Why:** CI must raise the limit to run the suite, and the write route keeps its own tighter budget.

## D-006 — search_path stays at the server default

**Chosen:** connect to Postgres without a startup `options` parameter.
**Rejected:** pinning `search_path=public` through `options="-c search_path=public"`.
**Why:** the deployed database is Neon through its PgBouncer pooler, which rejects a `search_path`
startup parameter outright ("unsupported startup parameter in options: search_path"). The pin would
have turned every health check and every query into a connection error on the live deployment, and a
session-level `SET` instead would leak onto other clients' pooled connections. The schema is owned by
the app and there is no second schema to shadow `public`, so the default is the safer setting here.
Found by running the integration suite against the staging database, not by reading the code.

## Limits of the free tier

- The limiter is per warm instance, not global.
- No managed Postgres backups: the restore drill plus a scheduled `pg_dump` is the story.
- Cold starts add about a second after idle.
