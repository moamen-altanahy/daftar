# دفتر الحسابات — Small Store Accounting System

A double-entry bookkeeping system for a small store: sales invoices, cost of goods, manual
journal entries, a trial balance, an income statement and a balance sheet. Every number on
screen is computed from real order data, and every report is derived from the ledger at the
moment you open it.

**Live app:** <https://daftar-murex-xi.vercel.app> · **API docs:** <https://daftar-murex-xi.vercel.app/docs>

**فيديو عربي (دقيقتان):** [docs/walkthrough-video.mp4](docs/walkthrough-video.mp4) · **دراسة الحالة (عربي/إنجليزي):** [docs/case-study.pdf](docs/case-study.pdf)

**Two-minute Arabic walkthrough:** [docs/walkthrough-video.mp4](docs/walkthrough-video.mp4) · **One-page case study (Arabic + English):** [docs/case-study.pdf](docs/case-study.pdf)

![Overview](docs/screenshots/01-overview-mobile.png)

## What it does

| Area | What you get |
| --- | --- |
| Invoices | 21,866 sales invoices loaded from a real order dataset, searchable by order number, category and market, with revenue, cost and margin per invoice. |
| Ledger | Real double entry. Each invoice posts a sale, its cost of goods and its settlement; the trial balance is derived from those postings, never stored as a total. |
| Manual entries | A journal-entry form that refuses unbalanced entries, unknown accounts, negative amounts and one-sided lines. Entries are saved to Postgres. |
| Reports | Trial balance (with a live balance check), income statement (revenue, COGS, gross margin, expenses, net profit) and balance sheet (cash, receivables, payables, retained earnings). |
| Periods | Every report can be scoped to a month, and the monthly series is computed from the same postings. |

## The accounting model

```
invoice        Dr 1100 Accounts receivable    Cr 4000 Sales revenue
cost of goods  Dr 5000 Cost of goods sold     Cr 1000 Cash
settlement     Dr 1000 Cash                   Cr 1100 Accounts receivable
```

The dataset records what each order sold for and the profit the seller booked on it, so
cost of goods is `revenue - profit` for the same lines. It does not record supplier payment
terms, so the model pays the supplier on the order date and collects from the customer on
the recorded ship date. Both choices are stated in the app's footer and here, and neither
adds a number the source does not contain.

## Data

Real orders from the **DataCo Smart Supply Chain** dataset (Mendeley Data, DOI
[10.17632/8gx2fvg2k6.5](https://doi.org/10.17632/8gx2fvg2k6.5)), filtered to 2017:
53,196 order lines, 21,866 invoices, 11,808,435.93 revenue, 1,304,085.11 profit. The exact
extract, the columns kept and the code that produced it are in [`data/SOURCE.md`](data/SOURCE.md).

## Architecture

```
browser (Arabic RTL UI)  ──►  FastAPI app (app/main.py)  ──►  app/logic.py   pure accounting logic
                                     │                            │
                                     └──►  app/db.py  ────────────┴──►  Postgres (production)
                                                                       SQLite (tests, local dev)
```

* `app/logic.py` has no HTTP and no database: postings, trial balance, income statement,
  balance sheet, entry validation. That is why the tests run without a server.
* `app/db.py` speaks both Postgres (production, Neon) and SQLite (local, tests) from the
  same `?`-placeholder SQL.
* `app/seed.py` loads the CSV into whichever database is configured.

## Run it locally

```bash
pip install -r requirements.txt
python -m app.seed data/dataco_2017.csv     # loads 21,866 invoices into books.db
uvicorn app.main:app --reload               # http://127.0.0.1:8000
```

## Tests

```bash
pytest -q
```

The suite checks that every invoice posts balanced entries, that the trial balance balances,
that the income statement equals the totals in the CSV, that the balance sheet balances, that
receivables clear on settlement, that unbalanced manual entries are rejected, and that the
real dataset loads with the expected totals.

## API

| Endpoint | What it returns |
| --- | --- |
| `GET /api/health` | invoice count and the covered date range |
| `GET /api/summary?month=YYYY-MM` | KPIs, monthly series, category ranking |
| `GET /api/invoices?month=&category=&q=&offset=&limit=` | paginated invoices |
| `GET /api/reports?month=` | trial balance, income statement, balance sheet |
| `GET /api/entries` | manual journal entries |
| `POST /api/entries` | post a journal entry, validated before it is saved |

## Data and deployment

The public demo runs on its own Neon project, separate from the staging database. The invoice
register is the DataCo 2017 extract loaded with `python -m app.seed data/dataco_2017.csv`; the
manual entries that ship with the demo are seeded alongside it. Read endpoints under `/api/` are
cached at the CDN for five minutes, except `/api/health`, `/api/status` and the write endpoints,
which are always live.

<!-- deploy 05:18 -->
<!-- deploy 05:28 -->
