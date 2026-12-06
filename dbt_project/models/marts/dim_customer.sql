with customers as (
    select * from {{ ref('stg_customers') }}
),

addresses as (
    select
        *,
        row_number() over (
            partition by customer_id
            order by is_default desc, updated_at desc
        ) as address_rank
    from {{ ref('stg_addresses') }}
),

regions as (
    select * from {{ ref('state_to_region') }}
)

select
    md5(cast(c.customer_id as text))                       as customer_key,
    c.customer_id,
    concat_ws(' ', c.first_name, c.last_name)              as full_name,
    c.email,
    c.signup_date,
    c.is_active,
    coalesce(a.city, 'Unknown')                            as city,
    coalesce(a.state, 'Unknown')                           as state,
    coalesce(a.country, 'Unknown')                         as country,
    coalesce(r.region, 'Unknown')                          as region
from customers c
left join addresses a
    on a.customer_id = c.customer_id
   and a.address_rank = 1
left join regions r
    on lower(r.state) = lower(a.state)
where not c.is_duplicate_customer        
union all

-- the "Unknown customer" row: orders whose customer doesn't exist point here instead of vanishing
select
    'unknown', null, 'Unknown customer', null, null, null,
    'Unknown', 'Unknown', 'Unknown', 'Unknown'