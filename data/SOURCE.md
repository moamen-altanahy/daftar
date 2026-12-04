# Source of the data

`dataco_2017.csv` is a filtered extract of the **DataCo Smart Supply Chain** order dataset.

- Publisher: Mendeley Data (Constante, F., Silva, F., Pereira, A., 2019)
- DOI: [10.17632/8gx2fvg2k6.5](https://doi.org/10.17632/8gx2fvg2k6.5)
- Original file: `DataCoSupplyChainDataset.csv`, 180,519 order lines, 2015-01-01 to 2018-01-31
- Extract in this repo: every order line with an order date in **calendar year 2017** (53,196 lines, 21,866 orders)
- Retrieved: 2026-12-04

Columns kept (personal fields such as customer name, email, password and street were dropped):

`order_id, order_date, ship_date, category, department, market, region, segment, shipping_mode, delivery_status, qty, sales, profit, discount, product, order_status`

How the extract was made:

```python
df = pd.read_csv("DataCoSupplyChainDataset.csv", encoding="latin-1")
df["order_date"] = pd.to_datetime(df["order date (DateOrders)"], format="%m/%d/%Y %H:%M")
df = df[df["order_date"].dt.year == 2017]
```

Totals of the extract, used as the expected values in the tests:

| Measure | Value |
| --- | --- |
| Order lines | 53,196 |
| Invoices (orders) | 21,866 |
| Revenue (sum of `Sales`) | 11,808,435.93 |
| Profit (sum of `Order Profit Per Order`) | 1,304,085.11 |
