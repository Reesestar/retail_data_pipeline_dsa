with source as (
    select * from {{ source('shop', 'orders') }}
)

select
    order_id,
    customer_id,
    shipping_address_id,
    order_date,
    lower(trim(status))                      as order_status,
    total_amount,
    order_date > now()                       as is_future_order,
    created_at,
    coalesce(updated_at, created_at)         as updated_at
from source