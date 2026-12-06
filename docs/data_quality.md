# Data Quality Report

## Summary

I investigated all seven source tables before building the warehouse. I found <N> data quality
problems across <N> tables. Every problem is handled in the dbt staging models (`analytics_stg`),
so the raw data in `staging` is never changed. Fixes are checked by dbt tests.

## How I investigated

- Profiling queries on the `staging` copy of the data (saved in `sql/exploration.sql`)
- Checks for: missing values, duplicates, inconsistent text, invalid numbers,
  broken links between tables, and impossible dates

## Problems found and how they were handled

| # | Table.column | Problem | Rows affected | Action | How handled |
|---|---|---|---|---|---|
| 1 | orders.status | Completed status appears in different casing and tenses | 137 | Fix | UPDATE staging.orders SET status = 'completed' WHERE status IN ('Completed', 'COMPLETE') |
| 2 | order_items.quantity | negative quantities | 1 | Flag & Exclude | Flagged `is_invalid_line` in `stg_order_items`; excluded from `fact_order_items`
| 3 | customers.customer_id| Customers with multiple customer id  | 10 | Flagged & Fix| excluded the ones with the latest dates|
| 4 | customers.email | Blank email values | 15 | Flagged | No fix made, only flagging|
| 5 | orders.order_date | Dates in the future | 6 | Flag | No fix made, only flagging |
| 6 | order_items.discount_pct | discount rate in whole numbers not percentage | 3651 | Fix | divided the discount by 100 |


## Decisions and assumptions

- **Revenue:** counts orders with status 'shipped', 'completed', 'processing', 'pending' ; excludes 'cancelled' and 'refunded' because those orders are credits.
- **Discount:** `discount_pct` is stored as whole numbers, so i divided them by 100 to change them to percentage
- **Customer address:** each customer's default address; if none, their most recently updated one.
- **Duplicate customers:** flagged and excluded and retained only the earliest registered information

## Row reconciliation

| Table | Rows in staging | Excluded | Rows in final table |
|---|---|---|---|
| order_items | 3651 | 5 (invalid lines) | 3646 |