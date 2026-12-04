import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app import logic
from app.seed import read_invoices

INVOICES = [
    {"order_id": "A", "order_date": "2017-01-05", "ship_date": "2017-01-08", "category": "Apparel",
     "market": "Europe", "segment": "Consumer", "qty": 2, "revenue": 100.0, "cogs": 60.0, "settled_date": "2017-01-08"},
    {"order_id": "B", "order_date": "2017-02-11", "ship_date": "2017-02-15", "category": "Cleats",
     "market": "Africa", "segment": "Home Office", "qty": 1, "revenue": 50.0, "cogs": 45.0, "settled_date": "2017-02-15"},
]


def test_every_invoice_posts_balanced_entries():
    for inv in INVOICES:
        lines = logic.invoice_postings(inv)
        debits = sum(l[1] for l in lines)
        credits = sum(l[2] for l in lines)
        assert round(debits, 2) == round(credits, 2)


def test_trial_balance_balances():
    lines = logic.build_ledger(INVOICES)
    tb = logic.trial_balance(lines)
    assert tb["balanced"]
    assert tb["total_debit"] == tb["total_credit"]


def test_income_statement_matches_the_source_rows():
    lines = logic.build_ledger(INVOICES)
    pnl = logic.income_statement(lines)
    assert pnl["revenue"] == 150.0
    assert pnl["cogs"] == 105.0
    assert pnl["gross_profit"] == 45.0
    assert pnl["gross_margin"] == 30.0


def test_balance_sheet_balances():
    lines = logic.build_ledger(INVOICES)
    bs = logic.balance_sheet(lines)
    assert bs["balanced"]
    assert bs["assets"] == bs["liabilities_and_equity"]


def test_receivables_clear_on_settlement():
    lines = logic.build_ledger(INVOICES)
    bs = logic.balance_sheet(lines)
    assert bs["receivables"] == 0.0


def test_manual_entry_must_balance():
    bad = {"entry_date": "2017-03-01", "memo": "rent",
           "lines": [{"account_code": "6100", "debit": 500, "credit": 0},
                     {"account_code": "1000", "debit": 0, "credit": 400}]}
    result = logic.validate_entry(bad)
    assert not result["ok"]
    assert any("غير متوازن" in e for e in result["errors"])


def test_manual_entry_posts_into_the_ledger():
    good = {"entry_date": "2017-03-01", "memo": "rent",
            "lines": [{"account_code": "6100", "debit": 500, "credit": 0},
                      {"account_code": "1000", "debit": 0, "credit": 500}]}
    result = logic.validate_entry(good)
    assert result["ok"]
    entry = {"id": "e1", "entry_date": "2017-03-01", "memo": "rent"}
    manual_lines = [dict(l, entry_id="e1", id="l%d" % i) for i, l in enumerate(result["lines"])]
    lines = logic.build_ledger(INVOICES, [entry], manual_lines)
    pnl = logic.income_statement(lines)
    assert pnl["expenses"] == 500.0
    assert pnl["net_profit"] == 45.0 - 500.0
    assert logic.trial_balance(lines)["balanced"]


def test_real_dataset_loads_and_totals_match():
    invoices = read_invoices()
    assert len(invoices) > 20000
    revenue = round(sum(i["revenue"] for i in invoices), 2)
    cogs = round(sum(i["cogs"] for i in invoices), 2)
    assert revenue > 11_000_000
    lines = logic.build_ledger(invoices)
    pnl = logic.income_statement(lines)
    assert round(pnl["revenue"], 2) == revenue
    assert round(pnl["cogs"], 2) == cogs
    assert logic.trial_balance(lines)["balanced"]
