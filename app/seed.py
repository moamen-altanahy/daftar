"""Load the sales invoices from the CSV into the database.

Run once per database:
    python -m app.seed data/dataco_2017.csv

The CSV is a real extract: DataCo Smart Supply Chain order lines (Mendeley Data,
DOI 10.17632/8gx2fvg2k6.5), filtered to calendar year 2017. Each order becomes one
invoice; revenue is the sum of the line totals and cost of goods is revenue minus
the profit the source records for those lines.
"""
import csv
import os
import sys
from collections import OrderedDict

from .db import Database, init_db

CSV_PATH = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data", "dataco_2017.csv")


def read_invoices(path=CSV_PATH):
    orders = OrderedDict()
    with open(path, newline="", encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            oid = row["order_id"]
            inv = orders.get(oid)
            if inv is None:
                inv = orders[oid] = {
                    "order_id": oid,
                    "order_date": row["order_date"],
                    "ship_date": row["ship_date"] or row["order_date"],
                    "category": row["category"],
                    "market": row["market"],
                    "segment": row["segment"],
                    "qty": 0,
                    "revenue": 0.0,
                    "cogs": 0.0,
                }
            sales = float(row["sales"] or 0)
            profit = float(row["profit"] or 0)
            inv["qty"] += int(float(row["qty"] or 0))
            inv["revenue"] += sales
            inv["cogs"] += sales - profit
    invoices = []
    for inv in orders.values():
        inv["revenue"] = round(inv["revenue"], 2)
        inv["cogs"] = round(inv["cogs"], 2)
        inv["settled_date"] = inv["ship_date"]
        invoices.append(inv)
    return invoices


def seed(db, path=CSV_PATH):
    init_db(db)
    invoices = read_invoices(path)
    db.execute("DELETE FROM invoices")
    db.executemany(
        "INSERT INTO invoices (order_id, order_date, ship_date, category, market, segment, qty, revenue, cogs, settled_date)"
        " VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
        [(i["order_id"], i["order_date"], i["ship_date"], i["category"], i["market"], i["segment"],
          i["qty"], i["revenue"], i["cogs"], i["settled_date"]) for i in invoices],
    )
    return len(invoices)


MANUAL_ENTRIES = [
    ("me-0001", "2017-03-04", "Cash sale of stock, paid at the counter", "2017-03-04T09:12:00Z",
     [("ml-0001a", "1000", 1450.00, 0.0), ("ml-0001b", "4000", 0.0, 1450.00)]),
    ("me-0002", "2017-05-19", "Supplier invoice for the June restock", "2017-05-19T14:03:00Z",
     [("ml-0002a", "5000", 3820.50, 0.0), ("ml-0002b", "2000", 0.0, 3820.50)]),
    ("me-0003", "2017-08-01", "Warehouse rent for August", "2017-08-01T08:00:00Z",
     [("ml-0003a", "6100", 900.00, 0.0), ("ml-0003b", "1000", 0.0, 900.00)]),
]


def seed_manual(db):
    """A few hand-written journal entries, so the manual-entry screens are not an empty table."""
    db.execute("DELETE FROM manual_lines")
    db.execute("DELETE FROM manual_entries")
    for entry_id, entry_date, memo, created_at, lines in MANUAL_ENTRIES:
        db.execute(
            "INSERT INTO manual_entries (id, entry_date, memo, created_at) VALUES (?, ?, ?, ?)",
            (entry_id, entry_date, memo, created_at),
        )
        db.executemany(
            "INSERT INTO manual_lines (id, entry_id, account_code, debit, credit) VALUES (?, ?, ?, ?, ?)",
            [(line_id, entry_id, code, debit, credit) for line_id, code, debit, credit in lines],
        )
    return len(MANUAL_ENTRIES), sum(len(e[4]) for e in MANUAL_ENTRIES)


def table_counts(db):
    """Every table the seed touched, with its row count, so the seed can be checked not assumed."""
    if db.pg:
        rows = db.query("SELECT table_name AS name FROM information_schema.tables WHERE table_schema = 'public' ORDER BY 1")
    else:
        rows = db.query("SELECT name FROM sqlite_master WHERE type = 'table' AND name NOT LIKE 'sqlite_%' ORDER BY 1")
    out = {}
    for row in rows:
        name = row["name"] if not isinstance(row, tuple) else row[0]
        try:
            n = db.query('SELECT COUNT(*) AS n FROM "' + name + '"')[0]["n"]
        except Exception:  # noqa: BLE001
            n = None
        out[name] = n
    return out


if __name__ == "__main__":
    path = sys.argv[1] if len(sys.argv) > 1 else CSV_PATH
    database = Database()
    n = seed(database, path)
    entries, lines = seed_manual(database)
    print(f"seeded {n} invoices and {entries} manual entries ({lines} lines) into {'postgres' if database.pg else database.sqlite_path}")
    for name, count in table_counts(database).items():
        print(f"  {name}: {count} rows")
