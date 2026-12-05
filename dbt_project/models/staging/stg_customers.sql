with source as (
    select * from {{ source('shop', 'customers') }}
),

cleaned as (
    select
        customer_id,
        initcap(trim(first_name))                 as first_name,
        initcap(trim(last_name))                  as last_name,
        nullif(lower(trim(email)), '')            as email,
        nullif(trim(phone), '')                   as phone,
        signup_date,
        is_active,
        created_at,
        coalesce(updated_at, created_at)          as updated_at
    from source
)

select
    *,
    email IS NOT NULL
        and row_number() over (partition by email order by updated_at desc, customer_id) > 1
        as is_duplicate_email
from cleaned