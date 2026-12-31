"""FastAPI app: the Arabic UI, a JSON API and the reports for the small-store books."""
import csv
import io
import os
from pathlib import Path
import uuid
from datetime import datetime, timezone

from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import HTMLResponse, JSONResponse, Response
from pydantic import BaseModel

from . import logic
from . import hardening
from . import demo
from . import portfolio_kit
from . import perf
from .db import Database, init_db
from .ui import PAGE

app = FastAPI(title="دفتر الحسابات", docs_url="/docs", redoc_url=None)


# Fluid CPU is spent on every request that reaches a function. The portfolio and our own monitors
# ask these two endpoints the same question over and over, and the answer is the same for minutes,
# so let the edge answer it instead of waking a function: a cached response is no CPU at all.
_CACHEABLE = ("/api/status", "/api/health")


@app.middleware("http")
async def cache_the_status_answers(request, call_next):
    response = await call_next(request)
    if request.method == "GET" and request.url.path in _CACHEABLE and response.status_code == 200:
        response.headers["Cache-Control"] = "public, s-maxage=300, stale-while-revalidate=600"
    return response

# request id, timing, security headers, gzip and one error shape for the whole API
_WRITE_LIMITER = hardening.WindowLimiter(limit=20, window_seconds=3600)
hardening.install(app, write_limiter=_WRITE_LIMITER, write_paths=("/api/entries",))
# JSON logs, the /status page, the error sink and the audit log
portfolio_kit.init(app, query=lambda sql, params=(): db().query(sql, params), execute=lambda sql, params=(): db().execute(sql, params), app_name='daftar', name_ar='دفتر الحسابات', status_path='/api/status', perf=perf.report)
demo.install(app, query=lambda sql, params=(): db().query(sql, params), audit=lambda q, **kw: portfolio_kit.audit(lambda sql, p=(): db().execute(sql, p), **kw), app_name='daftar', transaction=lambda: db().transaction())
from fastapi.middleware.gzip import GZipMiddleware  # noqa: E402
app.add_middleware(GZipMiddleware, minimum_size=600)
# times every /api request in this process, so /api/status can publish a p95 the app measured
app.add_middleware(perf.TimingMiddleware)
_db = None


def db():
    global _db
    if _db is None:
        _db = Database()
        init_db(_db)
    return _db


def load_invoices(month=None):
    sql = "SELECT * FROM invoices"
    params = ()
    if month:
        sql += " WHERE substr(order_date, 1, 7) = ?"
        params = (month,)
    sql += " ORDER BY order_date, order_id"
    return db().query(sql, params)


def load_manual(month=None):
    sql = "SELECT * FROM manual_entries"
    params = ()
    if month:
        sql += " WHERE substr(entry_date, 1, 7) = ?"
        params = (month,)
    sql += " ORDER BY entry_date, created_at"
    entries = db().query(sql, params)
    if not entries:
        return [], []
    ids = [e["id"] for e in entries]
    marks = ",".join("?" for _ in ids)
    lines = db().query(f"SELECT * FROM manual_lines WHERE entry_id IN ({marks})", tuple(ids))
    return entries, lines


def period_lines(month=None):
    invoices = load_invoices(month)
    entries, lines = load_manual(month)
    return logic.build_ledger(invoices, entries, lines), invoices


@app.get("/dashboard", response_class=HTMLResponse)
def dashboard():
    """The dashboard built from the star export: one self-contained file, no CDN."""
    return (Path(__file__).resolve().parent.parent / "dashboard" / "dashboard.html").read_text(encoding="utf-8")


@app.get("/", response_class=HTMLResponse)
def index():
    return PAGE


# The counts below are a full scan of the invoice table, so they are cached for a minute:
# a health check must measure the service, not the size of the register.
_HEALTH = {"at": 0.0, "row": None}


def _health_counts():
    import time as _time

    now = _time.time()
    if _HEALTH["row"] is not None and now - _HEALTH["at"] < 60:
        return _HEALTH["row"]
    row = db().query("SELECT COUNT(*) AS n, MIN(order_date) AS first_day, MAX(order_date) AS last_day FROM invoices")[0]
    _HEALTH.update({"at": now, "row": row})
    return row


@app.get("/api/health")
def health():
    # A cheap liveness query first, so a dead database still fails fast and loudly: the health
    # check has to open a connection, not describe one.
    try:
        db().query("SELECT 1")
        row = _health_counts()
    except Exception as exc:  # noqa: BLE001
        return JSONResponse({"status": "degraded", "database_engine": None,
                             "error": str(exc)[:200]}, status_code=503)
    engine, host = _engine()
    return {"status": "ok", "invoices": int(row["n"]), "first_day": row["first_day"], "last_day": row["last_day"],
            "database_engine": engine, "database_host": host,
            "commit": __import__("os").environ.get("VERCEL_GIT_COMMIT_SHA") or __import__("os").environ.get("GIT_COMMIT") or None}


def _engine():
    """Name the engine and host the report reads, so a fallback cannot pass as Postgres."""
    import os as _os
    from urllib.parse import urlparse

    handle = db()
    if getattr(handle, "pg", False):
        try:
            return "postgres", (urlparse(handle.url).hostname or "")
        except Exception:
            return "postgres", ""
    return "sqlite", _os.path.basename(getattr(handle, "sqlite_path", "") or "")


_AGG = {"at": 0.0, "key": None, "value": None}


def _cached_agg(key, build):
    """Aggregate answers are a full pass over the register: hold them for a minute so repeat
    visits and the site's own checks do not each pull the whole table from the database."""
    import time as _time

    now = _time.time()
    if _AGG["key"] == key and now - _AGG["at"] < 60:
        return _AGG["value"]
    value = build()
    _AGG.update({"at": now, "key": key, "value": value})
    return value


@app.get("/api/summary")
def summary(month: str = "", section: str = ""):
    month = month or None
    payload = _cached_agg(("summary", month), lambda: _summary_payload(month))
    try:
        return hardening.pick_section(payload, section)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))


def _summary_payload(month):
    lines, invoices = period_lines(month)
    pnl = logic.income_statement(lines)
    bs = logic.balance_sheet(lines)
    months = logic.monthly_summary(load_invoices())
    categories = logic.category_summary(invoices)[:8]
    settled = sum(1 for inv in invoices if inv["settled_date"])
    return {
        "month": month or "all",
        "kpis": {
            "orders": len(invoices),
            "revenue": pnl["revenue"],
            "gross_profit": pnl["gross_profit"],
            "gross_margin": pnl["gross_margin"],
            "net_profit": pnl["net_profit"],
            "cash": bs["cash"],
            "receivables": bs["receivables"],
            "settled_orders": settled,
        },
        "months": months,
        "categories": categories,
    }


def _invoice_filter(month, category, q):
    """The invoice list's filters as SQL, so the database sends one page and a count, not the register."""
    clauses, params = [], []
    if month:
        clauses.append("substr(order_date, 1, 7) = ?")
        params.append(month)
    if category:
        clauses.append("category = ?")
        params.append(category)
    if q:
        needle = "%" + q.strip().lower() + "%"
        clauses.append("(LOWER(CAST(order_id AS TEXT)) LIKE ? OR LOWER(COALESCE(category, '')) LIKE ?"
                       " OR LOWER(COALESCE(market, '')) LIKE ?)")
        params.extend([needle, needle, needle])
    return (" WHERE " + " AND ".join(clauses)) if clauses else "", tuple(params)


@app.get("/api/invoices")
def invoices(month: str = "", category: str = "", q: str = "", limit: int = 40, offset: int = 0):
    # Filter and page in SQL. The register is 21,866 rows, and pulling all of them across the
    # database's network allowance to show forty is what exhausts a free Neon project.
    month = month or None
    limit = max(1, min(limit, 200))
    offset = max(0, offset)
    where, params = _invoice_filter(month, category, q)
    total = int(db().query("SELECT COUNT(*) AS n FROM invoices" + where, params)[0]["n"])
    page = db().query("SELECT * FROM invoices" + where + " ORDER BY order_date, order_id LIMIT ? OFFSET ?",
                      params + (limit, offset))
    for r in page:
        r["profit"] = round(float(r["revenue"]) - float(r["cogs"]), 2)
        r["margin"] = round(r["profit"] / float(r["revenue"]) * 100, 2) if r["revenue"] else 0.0
    return {"total": total, "offset": offset, "limit": limit, "rows": page}


@app.get("/api/reports")
def reports(month: str = ""):
    month = month or None
    return _cached_agg(("reports", month), lambda: _reports_payload(month))


def _reports_payload(month):
    lines, _ = period_lines(month)
    return {"month": month or "all", "trial_balance": logic.trial_balance(lines),
            "pnl": logic.income_statement(lines), "balance_sheet": logic.balance_sheet(lines),
            "accounts": [{"code": c, "name_ar": a["ar"], "name_en": a["en"], "type": a["type"]}
                         for c, a in logic.ACCOUNTS.items()]}


@app.get("/api/reports.csv")
def reports_csv(month: str = ""):
    """Downloadable report: trial balance, income statement and balance sheet for the chosen month (or all)."""
    month = month or None
    lines, _ = period_lines(month)
    tb = logic.trial_balance(lines)
    pnl = logic.income_statement(lines)
    bs = logic.balance_sheet(lines)
    out = io.StringIO()
    w = csv.writer(out)
    w.writerow(["Report period", month or "all"])
    w.writerow([])
    w.writerow(["Trial balance"])
    w.writerow(["code", "account", "type", "debit", "credit", "balance"])
    for r in tb["rows"]:
        w.writerow([r["code"], r["name_en"], r["type"], r["debit"], r["credit"], r["balance"]])
    w.writerow([])
    w.writerow(["Income statement"])
    for k, v in pnl.items():
        w.writerow([k, v])
    w.writerow([])
    w.writerow(["Balance sheet"])
    for k, v in bs.items():
        w.writerow([k, v])
    name = "report-%s.csv" % (month or "all")
    return Response("\ufeff" + out.getvalue(), media_type="text/csv; charset=utf-8",
                    headers={"Content-Disposition": 'attachment; filename="%s"' % name})


@app.get("/api/entries")
def entries(month: str = ""):
    month = month or None
    rows, lines = load_manual(month)
    grouped = {}
    for ln in lines:
        grouped.setdefault(ln["entry_id"], []).append(ln)
    for r in rows:
        r["lines"] = grouped.get(r["id"], [])
        r["total"] = round(sum(float(l["debit"]) for l in r["lines"]), 2)
    return {"rows": rows}


class EntryLine(BaseModel):
    account_code: str
    debit: float = 0
    credit: float = 0


class EntryIn(BaseModel):
    entry_date: str
    memo: str
    lines: list[EntryLine]


@app.post("/api/entries")
def create_entry(entry: EntryIn):
    payload = entry.model_dump()
    result = logic.validate_entry(payload)
    if not result["ok"]:
        raise HTTPException(status_code=400, detail=result["errors"])
    entry_id = uuid.uuid4().hex[:16]
    now = datetime.now(timezone.utc).isoformat(timespec="seconds")
    database = db()
    database.execute("INSERT INTO manual_entries (id, entry_date, memo, created_at) VALUES (?, ?, ?, ?)",
                     (entry_id, payload["entry_date"], payload["memo"].strip(), now))
    database.executemany(
        "INSERT INTO manual_lines (id, entry_id, account_code, debit, credit) VALUES (?, ?, ?, ?, ?)",
        [(uuid.uuid4().hex[:16], entry_id, ln["account_code"], ln["debit"], ln["credit"])
         for ln in result["lines"]],
    )
    return {"ok": True, "id": entry_id, "total_debit": result["total_debit"],
            "total_credit": result["total_credit"]}
