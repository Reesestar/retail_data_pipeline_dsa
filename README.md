# Retail Data Pipeline

An end-to-end ELT pipeline that extracts an online shop's data from a PostgreSQL source,
loads it into a warehouse incrementally, and models it into a tested star schema with dbt.

## Architecture
```mermaid
flowchart LR
    A[(Supabase Postgres<br/>schema shop<br/>read-only source)] -->|src/main.py<br/>full + incremental loads| B[(retail_dw.staging<br/>raw copies)]
    B -->|dbt stg_ models<br/>clean and standardise| C[(retail_dw.analytics_stg<br/>clean views)]
    C -->|dbt marts<br/>dimensions, facts, tests| D[(retail_dw.analytics<br/>star schema)]
    D --> E[sql/analysis_queries.sql<br/>5 business questions]
    B -.-> F[(retail_dw.etl<br/>watermarks and run log)]
```

## Tech stack
Python (pandas, SQLAlchemy), PostgreSQL, dbt Core, Bash, Git

## Extraction approach: Python
Use Python to better understnad the backend design as opposed to using an already nade extraction tool.

## Data model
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
**Design decision:** I denormalised the category into dim_product and the customer address into dim_customer, instead of keeping separate category and address dimensions. This means analysts need fewer joins which keeps queries simpler and faster. The trade-off is that the same category name appears on every product in it. Also address changes overwrites the old value so historical orders shows the customer current city and country.

## Setup
1. Clone the repo and create a virtual environment:
   python3 -m venv .venv && source .venv/bin/activate
2. Install packages: pip install -r requirements.txt
3. Copy .env.example to .env and fill in the source and warehouse details
4. Create the warehouse tables: python src/setup_warehouse.py
5. Set up dbt's connection: <how profiles.yml should look, without the password>

## How to run
- Whole pipeline: ./run_pipeline.sh
- Or step by step: python src/main.py, python src/verify_counts.py, python src/run_dbt.py build

## How the load works
- Full loads for categories and products; incremental loads (watermark on updated_at) for the rest
- Upserts on the primary key, so re-runs never create duplicates
- Retries connection failures 3 times; failures are logged and recorded in etl.pipeline_run_log


## dbt models and tests
- Layers: staging (raw) -> analytics_stg (cleaned views) -> analytics (star schema)
- 14 tests, including unique, not_null, relationships and accepted_values; all passing
- Incremental model: fact_order_items
- Seed: state_to_region
- Lineage graph: ![Lineage graph](docs/lineage_graph.png)

## Analysis
Five business questions answered in sql/analysis_queries.sql, each with an interpretation.

## Data quality
Problems found and how each was handled: docs/data_quality.md

## What I would do next

- **Track address history (SCD Type 2):** customer addresses are currently overwritten (Type 1),
  so historical sales by city reflect where customers live now. A dbt snapshot would preserve each version.
- **Schedule and monitor the pipeline:** it runs manually today. Airflow would schedule it nightly,
  and a Slack alert on failure would mean problems are seen straight away.
- **Build a dashboard:** a Tableau dashboard on the star schema would make the five
  business answers available to non-technical users.