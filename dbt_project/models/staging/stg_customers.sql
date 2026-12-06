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
),

matched as (
    select
        *,
        case
            when email is null or phone is null then customer_id     
            else first_value(customer_id) over (
                     partition by email, phone
                     order by signup_date, customer_id
                 )
        end as master_customer_id
    from cleaned
)

select
    *,
    customer_id <> master_customer_id as is_duplicate_customer
from matched