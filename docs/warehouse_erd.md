# Warehouse ERD (analytics schema)

```mermaid
erDiagram
    DIM_CUSTOMER ||--o{ FACT_ORDER_ITEMS : "places"
    DIM_PRODUCT  ||--o{ FACT_ORDER_ITEMS : "sold as"
    DIM_DATE     ||--o{ FACT_ORDER_ITEMS : "ordered on"
    DIM_CUSTOMER ||--o{ FACT_PAYMENTS    : "pays"
    DIM_DATE     ||--o{ FACT_PAYMENTS    : "paid on"

    DIM_CUSTOMER {
        text customer_key PK
        bigint customer_id
        text full_name
        text email
        date signup_date
        text active_customer
        text city
        text country
        text adress_type
    }
    DIM_PRODUCT {
        text product_key PK
        bigint product_id
        text sku
        text product_name
        text category_name
        numeric unit_price
        numeric cost_price
        text active_product
    }
    DIM_DATE {
        int date_key PK
        date full_date
        int month
        text month_name
        int quarter
        int year
        date order_date
    }
    FACT_ORDER_ITEMS {
        text order_item_key PK
        bigint order_item_id
        bigint order_id
        text customer_key FK
        text product_key FK
        int order_date_key FK
        text order_status
        int quantity
        numeric unit_price
        numeric discount_pct
        numeric gross_amount
        numeric net_amount
    }
    FACT_PAYMENTS {
        text payment_key PK
        bigint payment_id
        bigint order_id
        text customer_key FK
        int payment_date_key FK
        text payment_method
        text payment_status
        numeric amount
        text transaction_ref
    }
```

**Grain:** one row in `fact_order_items` is one product line on one order; one row in `fact_payments` is one payment attempt.

**Design decision:** <I denormalised the category into dim_product and the customer address into dim_customer, instead of keeping separate category and address dimensions. This means analysts need fewer joins which keeps queries simpler and faster. The trade-off is that the same category name appears on every product in it. Also address changes overwrites the old value so historical orders shows the customer current city and country.>