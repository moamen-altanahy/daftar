# Case study: Daftar: small-store accounting

**Live.** <https://daftar-murex-xi.vercel.app> · **Status.** <https://daftar-murex-xi.vercel.app/status> · **Guided demo.** <https://daftar-murex-xi.vercel.app/demo> ·
**Code.** <https://github.com/moamen-altanahy/daftar>

## The problem

A small shop keeps its books in a spreadsheet. Sales and cost of goods live in different tabs, VAT gets mixed into revenue, and the trial balance is a formula someone edits by hand. When a month looks wrong, nobody can say which entry moved the number.

## What was built

A double-entry bookkeeping service: sales invoices with cost of goods, manual journal entries, and a trial balance, income statement and balance sheet derived from the ledger at the moment you open them. The invariant it protects is that every report comes from posted journal lines, never from a stored total, so a report cannot disagree with the ledger.

## How it is put together

FastAPI on a Vercel Python function, PostgreSQL, one HTML page served by the same function, CI on GitHub Actions. The detail is in `docs/ARCHITECTURE.md`, and every decision a reader would question is in
`docs/DECISIONS.md`.

## The hard parts, and what was done about them

1. **A report that disagreed with the ledger.** An early version stored report totals for speed, and a cancelled entry left a stale number behind. Every report is now computed from posted lines inside one query, and a test posts, reverses and re-reads the reports to prove they agree.
2. **A health check that measured the table, not the service.** The health route ran COUNT, MIN and MAX over all 21,866 invoices on every call, which put p95 at 140.6 ms. It now runs a cheap liveness query and serves the register counts from a sixty-second cache; the number after the fix is on the status page.
3. **An audit write that answered 201 and wrote nothing.** The audit helper went through the read path, which does not commit, so the row was rolled back when the connection closed. The kit now takes a separate write path and every caller passes it, and the guided demo reads the row back to prove it landed.

## Results, measured

The status page at `https://daftar-murex-xi.vercel.app/status` carries the live figures and the link to the run that produced
them: the test count and the coverage the runner printed, the last CI run, the measured p95 from the
load test, the health check, and the restore drill that compared row counts table by table.

## Seed data

21,866 invoices from a real 2017 order register, loaded by a seed script that can be re-run; the empty-register and invalid-entry cases are covered by tests rather than by seeding junk.

## What is deliberately not there

No user accounts on the three analysis apps: the data is a published register, and a login would add
personal data without adding anything a visitor needs. The rate limiter counts per warm serverless
instance, not globally, because a shared store is a dependency the free tier does not provide. There
are no managed database backups: the restore drill in CI plus a `pg_dump` export is the backup story,
and it is written down in `docs/RUNBOOK.md` rather than implied.
