-- Business rule: after excluding invalid lines, no order line should have negative revenue.
-- The test FAILS if this query returns any rows.
select order_item_id, net_amount
from {{ ref('fact_order_items') }}
where net_amount < 0