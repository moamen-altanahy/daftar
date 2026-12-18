# Architecture — Daftar small-store accounting

**Live.** <https://daftar-murex-xi.vercel.app> · **Status.** <https://daftar-murex-xi.vercel.app/status> · **Health.** <https://daftar-murex-xi.vercel.app/api/health> ·
**API docs.** <https://daftar-murex-xi.vercel.app/docs>

## Components

| Layer | Technology | Why |
| --- | --- | --- |
| API | FastAPI on a Vercel Python function | one deploy unit, typed routes, OpenAPI for free |
| Database | PostgreSQL (`psycopg`) | the reports are SQL aggregates over the whole register, not sums in Python |
| Cache | in-process, per report | repeated report reads in one warm instance reuse the computed payload |
| Frontend | one HTML page served by the API | no second deploy to keep in sync |
| Hosting | Vercel | the repository is the deployment |

## Request path

Browser → Vercel → `api/index.py` → FastAPI → PostgreSQL.

In order: request id and timing (`app/hardening.py`) → security headers → access-log line
(`app/portfolio_kit.py`) → write rate limit → route → SQL → JSON. Every error carries the request id.
Writes also append a row to `audit_log`; browser errors land in `error_events`.

## Data model

| Table | Carries |
| --- | --- |
| `invoices` | the seeded sales orders, one row per invoice |
| `manual_entries` | manual journal entries |
| `manual_lines` | the debit and credit lines of a manual entry |
| `audit_log` | who changed what, when, under which request id |
| `error_events` | browser and server errors, with the request id |

## Where the numbers on the status page come from

| Number | Source |
| --- | --- |
| test count | `junit.xml` from pytest, read by `scripts/status_report.py` |
| coverage | `coverage.json` from `coverage run -m pytest` |
| last CI run | `GITHUB_RUN_ID`, `GITHUB_SHA` and `GITHUB_REF_NAME` of the run that wrote `status.json` |
| response time | `scripts/load-test.mjs` (p95) and the live database round trip on `/api/status` |
| health | a live query against PostgreSQL on every `/api/health` call |
| errors | `error_events` rows in the last 24 hours |

## Known limits

- The rate limiter counts per warm serverless instance, not globally.
- No managed database backups on the free tier: the restore drill in CI plus a `pg_dump` export is
  the backup story.
- Cold starts add roughly a second to the first request after idle.
