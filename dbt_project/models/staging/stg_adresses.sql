with source as (
    select * from {{ source('shop', 'addresses') }}
)

select
    address_id,
    customer_id,
    lower(trim(address_type))                         as address_type,
    nullif(trim(address_line), '')                    as address_line,
    coalesce(initcap(nullif(trim(city), '')), 'Unknown')   as city,
    coalesce(initcap(nullif(trim(state), '')), 'Unknown')  as state,
    country,
    nullif(trim(postal_code), '')                     as postal_code,
    coalesce(is_default, false)                       as is_default,
    created_at,
    coalesce(updated_at, created_at)                  as updated_at
from source