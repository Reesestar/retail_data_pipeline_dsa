with payments as (
    select * from {{ ref('stg_payments') }}
),

orders as (
    select order_id, customer_id from {{ ref('stg_orders') }}
),

customers as (
    select customer_id, master_customer_id from {{ ref('stg_customers') }}
),

dim_customer as (
    select customer_key, customer_id from {{ ref('dim_customer') }}
)

select
    md5(cast(p.payment_id as text))                                as payment_key,
    p.payment_id,
    p.order_id,
    coalesce(dc.customer_key, 'unknown')                           as customer_key,
    to_char(coalesce(p.paid_at, p.created_at), 'YYYYMMDD')::int    as payment_date_key,
    p.payment_method,
    p.payment_status,
    p.amount
from payments p
left join orders o
    on o.order_id = p.order_id
left join customers c
    on c.customer_id = o.customer_id
left join dim_customer dc
    on dc.customer_id = c.master_customer_id