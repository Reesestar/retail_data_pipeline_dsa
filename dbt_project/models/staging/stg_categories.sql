with source as (
    select * from {{ source('shop', 'categories') }}
)

select
    category_id,
    initcap(trim(category_name))         as category_name,
    nullif(trim(description), '')        as description,
    created_at,
    coalesce(updated_at, created_at)     as updated_at
from source