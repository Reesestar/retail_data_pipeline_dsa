with source as (
    select * from {{ source('shop', 'products') }}
)

select
    product_id,
    category_id,
    upper(trim(sku))                         as sku,
    initcap(trim(product_name))              as product_name,
    unit_price,
    cost_price,
    coalesce(is_active, true)                as is_active,
    unit_price is null or unit_price <= 0    as is_invalid_price,
    created_at,
    coalesce(updated_at, created_at)         as updated_at
from source