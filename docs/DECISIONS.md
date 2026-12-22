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


## Security

The controls, the file that enforces them, and the live URL where a reader can watch each one answer.
No account is needed for any of these.

**Writes need the admin token.** `app/portfolio_kit.py` refuses a write without it before the route
runs. The refusal names the reason and carries the request id that ties it to the log:
`GET https://daftar-murex-xi.vercel.app/api/demo/refuse` answers `403` with
`{"status":403,"error":"forbidden","message":"this route needs an admin session; an anonymous visitor is refused here exactly as the real write routes refuse"}`.

**Rate limits.** Every write path is counted per session (or per IP when anonymous) in a sliding
window, and over the budget the answer is `429` with `Retry-After`. The demo route keeps its own
smaller budget so a visitor can watch the limiter answer without spending the app's real one:
`GET https://daftar-murex-xi.vercel.app/api/demo/limited` answers `200 {"used":1,"limit":3,"window_seconds":60}`
and the fourth call in a minute answers `429`.

**Validation refuses bad input by field.** A malformed write is a `422` naming the field, not a 500:
`POST /api/demo/write` with `{}` answers
`{"error":"validation_error","fields":{"note":"required when no amount is given"},"status":422,"request_id":"…"}`.

**The audit log is a table, and it is the only place a write is recorded.** Every write leaves a row
with actor, action, entity, the record, the request id and the IP; there is no route that edits or
deletes one. A visitor can read the demo rows at
`GET https://daftar-murex-xi.vercel.app/api/demo/audit`.

**Headers on every response.** `content-security-policy` (`frame-ancestors 'none'`, scripts only from
this origin and jsDelivr), `strict-transport-security`, `x-content-type-options: nosniff`,
`x-frame-options: DENY`, `referrer-policy: no-referrer`, `permissions-policy` with geolocation,
microphone and camera off, and `X-Request-Id`.

**Error cases a visitor can try.** `GET /api/demo/limits` lists the invalid inputs the app refuses,
with the status and the message each one gets, so the limits are readable rather than described.
