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


if __name__ == "__main__":
    path = sys.argv[1] if len(sys.argv) > 1 else CSV_PATH
    database = Database()
    n = seed(database, path)
    print(f"seeded {n} invoices into {'postgres' if database.pg else database.sqlite_path}")
