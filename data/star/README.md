# Star export

Written by `scripts/export_star.py` out of the app's own database (`../daftar.db`). No row is typed by hand; an empty table is written with its header and says 0 rows.

| file | table | rows | columns |
| --- | --- | --- | --- |
| `invoices` | invoices | 21866 | order_id, order_date, ship_date, category, market, segment, qty, revenue, cogs, settled_date |
| `manual_lines` | manual_lines | 6 | id, entry_id, account_code, debit, credit |

Fact tables keep the grain of their source table: one row per record. Dimension tables are the tables marked `dim_`; join them on the id column they share with the fact table (`party_id`, `invoice_id`, `code`, ...).
