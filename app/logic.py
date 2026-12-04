"""The accounting logic. Pure functions, no HTTP, no database.

Every report in the app is derived from two sources:
  1. the sales invoices (seeded from the real dataset),
  2. the manual journal entries a bookkeeper types in.

An invoice posts three double entries:
  sale        Dr 1100 Accounts receivable   Cr 4000 Sales revenue
  cost        Dr 5000 Cost of goods sold    Cr 1000 Cash  (paid to the supplier on the order date)
  settlement  Dr 1000 Cash                  Cr 1100 Accounts receivable (on the ship date)
"""
from collections import OrderedDict

ACCOUNTS = OrderedDict([
    ("1000", {"ar": "النقدية", "en": "Cash", "type": "asset"}),
    ("1100", {"ar": "العملاء (مدينون)", "en": "Accounts receivable", "type": "asset"}),
    ("2100", {"ar": "الموردون (دائنون)", "en": "Accounts payable", "type": "liability"}),
    ("3000", {"ar": "رأس المال والأرباح المحتجزة", "en": "Capital and retained earnings", "type": "equity"}),
    ("4000", {"ar": "إيرادات المبيعات", "en": "Sales revenue", "type": "income"}),
    ("5000", {"ar": "تكلفة المبيعات", "en": "Cost of goods sold", "type": "expense"}),
    ("6100", {"ar": "مصروفات تشغيل", "en": "Operating expenses", "type": "expense"}),
])

DEBIT_NORMAL = {"asset", "expense"}


def invoice_postings(inv):
    """Return the journal lines an invoice creates, as (code, debit, credit, date)."""
    revenue = round(float(inv["revenue"]), 2)
    cogs = round(float(inv["cogs"]), 2)
    order_date = inv["order_date"]
    ship_date = inv.get("settled_date") or inv.get("ship_date") or order_date
    lines = [
        ("1100", revenue, 0.0, order_date),
        ("4000", 0.0, revenue, order_date),
        ("5000", cogs, 0.0, order_date),
        ("1000", 0.0, cogs, order_date),
        ("1000", revenue, 0.0, ship_date),
        ("1100", 0.0, revenue, ship_date),
    ]
    return [ln for ln in lines if ln[1] or ln[2]]


def build_ledger(invoices, manual_entries=(), manual_lines=()):
    """Flatten invoices and manual entries into one list of journal lines."""
    lines = []
    for inv in invoices:
        for code, debit, credit, date in invoice_postings(inv):
            lines.append({"account_code": code, "debit": debit, "credit": credit,
                          "date": date, "source": "invoice", "ref": inv["order_id"]})
    by_entry = {}
    for ln in manual_lines:
        by_entry.setdefault(ln["entry_id"], []).append(ln)
    for entry in manual_entries:
        for ln in by_entry.get(entry["id"], []):
            lines.append({"account_code": ln["account_code"], "debit": round(float(ln["debit"]), 2),
                          "credit": round(float(ln["credit"]), 2), "date": entry["entry_date"],
                          "source": "manual", "ref": entry["memo"]})
    return lines


def trial_balance(lines):
    totals = {}
    for ln in lines:
        acc = totals.setdefault(ln["account_code"], {"debit": 0.0, "credit": 0.0})
        acc["debit"] += ln["debit"]
        acc["credit"] += ln["credit"]
    rows = []
    for code in ACCOUNTS:
        if code not in totals:
            continue
        debit = round(totals[code]["debit"], 2)
        credit = round(totals[code]["credit"], 2)
        balance = round(debit - credit, 2)
        rows.append({
            "code": code,
            "name_ar": ACCOUNTS[code]["ar"],
            "name_en": ACCOUNTS[code]["en"],
            "type": ACCOUNTS[code]["type"],
            "debit": debit,
            "credit": credit,
            "balance": balance,
        })
    total_debit = round(sum(r["debit"] for r in rows), 2)
    total_credit = round(sum(r["credit"] for r in rows), 2)
    return {"rows": rows, "total_debit": total_debit, "total_credit": total_credit,
            "balanced": abs(total_debit - total_credit) < 0.005}


def income_statement(lines):
    revenue = cogs = expenses = 0.0
    for ln in lines:
        code = ln["account_code"]
        net = ln["credit"] - ln["debit"]
        if code == "4000":
            revenue += net
        elif code == "5000":
            cogs -= net
        elif code == "6100":
            expenses -= net
    gross = revenue - cogs
    net_profit = gross - expenses
    return {
        "revenue": round(revenue, 2),
        "cogs": round(cogs, 2),
        "gross_profit": round(gross, 2),
        "gross_margin": round(gross / revenue * 100, 2) if revenue else 0.0,
        "expenses": round(expenses, 2),
        "net_profit": round(net_profit, 2),
        "net_margin": round(net_profit / revenue * 100, 2) if revenue else 0.0,
    }


def balance_sheet(lines):
    """Assets, liabilities and equity as of the end of the period."""
    balances = {}
    for ln in lines:
        balances[ln["account_code"]] = balances.get(ln["account_code"], 0.0) + ln["debit"] - ln["credit"]
    cash = round(balances.get("1000", 0.0), 2)
    ar = round(balances.get("1100", 0.0), 2)
    ap = round(-balances.get("2100", 0.0), 2)
    revenue = -balances.get("4000", 0.0)
    cogs = balances.get("5000", 0.0)
    expenses = balances.get("6100", 0.0)
    retained = round(revenue - cogs - expenses + balances.get("3000", 0.0) * -1, 2)
    assets = round(cash + ar, 2)
    return {
        "cash": cash,
        "receivables": ar,
        "assets": assets,
        "payables": ap,
        "retained_earnings": retained,
        "liabilities_and_equity": round(ap + retained, 2),
        "balanced": abs(assets - (ap + retained)) < 0.05,
    }


def validate_entry(entry):
    """A journal entry must have a date, a memo, at least two lines, and balance."""
    errors = []
    if not entry.get("entry_date"):
        errors.append("التاريخ مطلوب")
    if not (entry.get("memo") or "").strip():
        errors.append("البيان مطلوب")
    lines = entry.get("lines") or []
    clean = []
    for ln in lines:
        code = str(ln.get("account_code") or "").strip()
        debit = round(float(ln.get("debit") or 0), 2)
        credit = round(float(ln.get("credit") or 0), 2)
        if not code and not debit and not credit:
            continue
        if code not in ACCOUNTS:
            errors.append(f"حساب غير معروف: {code}")
        if debit < 0 or credit < 0:
            errors.append("المبالغ لا تكون سالبة")
        if debit and credit:
            errors.append("السطر لا يكون مديناً ودائناً في نفس الوقت")
        clean.append({"account_code": code, "debit": debit, "credit": credit})
    if len(clean) < 2:
        errors.append("القيد يحتاج سطرين على الأقل")
    total_debit = round(sum(l["debit"] for l in clean), 2)
    total_credit = round(sum(l["credit"] for l in clean), 2)
    if abs(total_debit - total_credit) > 0.005:
        errors.append(f"القيد غير متوازن: مدين {total_debit} مقابل دائن {total_credit}")
    if not any(l["debit"] for l in clean) or not any(l["credit"] for l in clean):
        errors.append("القيد يحتاج طرفاً مديناً وطرفاً دائناً")
    return {"ok": not errors, "errors": errors, "lines": clean,
            "total_debit": total_debit, "total_credit": total_credit}


def category_summary(invoices):
    buckets = {}
    for inv in invoices:
        key = inv["category"] or "غير مصنّف"
        b = buckets.setdefault(key, {"category": key, "revenue": 0.0, "cogs": 0.0, "orders": 0})
        b["revenue"] += float(inv["revenue"])
        b["cogs"] += float(inv["cogs"])
        b["orders"] += 1
    rows = []
    for b in buckets.values():
        profit = b["revenue"] - b["cogs"]
        rows.append({"category": b["category"], "orders": b["orders"],
                     "revenue": round(b["revenue"], 2), "cogs": round(b["cogs"], 2),
                     "profit": round(profit, 2),
                     "margin": round(profit / b["revenue"] * 100, 2) if b["revenue"] else 0.0})
    rows.sort(key=lambda r: r["profit"], reverse=True)
    return rows


def monthly_summary(invoices):
    buckets = {}
    for inv in invoices:
        month = (inv["order_date"] or "")[:7]
        b = buckets.setdefault(month, {"month": month, "revenue": 0.0, "cogs": 0.0, "orders": 0})
        b["revenue"] += float(inv["revenue"])
        b["cogs"] += float(inv["cogs"])
        b["orders"] += 1
    rows = []
    for month in sorted(buckets):
        b = buckets[month]
        profit = b["revenue"] - b["cogs"]
        rows.append({"month": month, "orders": b["orders"], "revenue": round(b["revenue"], 2),
                     "profit": round(profit, 2),
                     "margin": round(profit / b["revenue"] * 100, 2) if b["revenue"] else 0.0})
    return rows
