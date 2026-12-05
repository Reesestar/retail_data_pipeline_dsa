with source as (
    select * from {{ source('shop', 'order_items') }}
)

select
    order_item_id,
    order_id,
    product_id,
    quantity,
    unit_price,
    coalesce(discount_pct, 0)                                 as discount_rate,
    quantity is null or quantity <= 0
        or unit_price is null or unit_price <= 0             as is_invalid_line,
    created_at,
    coalesce(updated_at, created_at)                          as updated_at
from source