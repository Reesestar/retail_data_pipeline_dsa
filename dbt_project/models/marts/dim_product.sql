with products as (
    select * from {{ ref('stg_products') }}
),

categories as (
    select * from {{ ref('stg_categories') }}
)

select
    md5(cast(p.product_id as text))              as product_key,
    p.product_id,
    p.sku,
    p.product_name,
    coalesce(c.category_name, 'Unknown')         as category_name,
    p.unit_price,
    p.cost_price,
    p.is_active,
    p.is_invalid_price
from products p
left join categories c
    on c.category_id = p.category_id

union all

-- the "Unknown product" row: order lines whose product doesn't exist point here
select
    'unknown', null, null, 'Unknown product', 'Unknown', null, null, false, false