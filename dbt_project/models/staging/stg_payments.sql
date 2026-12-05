with source as (
    select * from {{ source('shop', 'payments') }}
)

select
    payment_id,
    order_id,
    lower(trim(payment_method))              as payment_method,
    lower(trim(payment_status))              as payment_status,
    amount,
    nullif(trim(transaction_ref), '')        as transaction_ref,
    paid_at,
    created_at,
    coalesce(updated_at, created_at)         as updated_at
from source