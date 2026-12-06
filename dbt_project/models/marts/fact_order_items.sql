{{
    config(
        materialized = 'incremental',
        unique_key   = 'order_item_id'
    )
}}

with items as (
    select * from {{ ref('stg_order_items') }}
    where not is_invalid_line                 
),

orders as (
    select * from {{ ref('stg_orders') }}
),

customers as (
    select customer_id, master_customer_id from {{ ref('stg_customers') }}
),

dim_customer as (
    select customer_key, customer_id from {{ ref('dim_customer') }}
),

dim_product as (
    select product_key, product_id from {{ ref('dim_product') }}
),

joined as (
    select
        md5(cast(i.order_item_id as text))                         as order_item_key,
        i.order_item_id,
        i.order_id,
        coalesce(dc.customer_key, 'unknown')                       as customer_key,
        coalesce(dp.product_key, 'unknown')                        as product_key,
        to_char(o.order_date, 'YYYYMMDD')::int                     as order_date_key,
        o.order_status,
        i.quantity,
        i.unit_price,
        i.discount_rate,
        i.quantity * i.unit_price                                  as gross_amount,
        round(i.quantity * i.unit_price * (1 - i.discount_rate), 2) as net_amount,
        greatest(i.updated_at, o.updated_at)                       as updated_at
    from items i
    join orders o                                                  
        on o.order_id = i.order_id
    left join customers c
        on c.customer_id = o.customer_id
    left join dim_customer dc
        on dc.customer_id = c.master_customer_id                   
    left join dim_product dp
        on dp.product_id = i.product_id
)

select * from joined

{% if is_incremental() %}
-- on later runs, only lines whose item or order changed since the newest row already in the table
where updated_at >= (select max(updated_at) from {{ this }})
{% endif %}