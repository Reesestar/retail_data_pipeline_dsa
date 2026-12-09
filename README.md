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
I chose to implement the extraction process using Python rather than relying on a pre-built extraction tool. This gave me the opportunity to understand the underlying mechanics of data extraction and loading, as well as how the different components of the pipeline interact.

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
**Design decision:** I denormalised product category information into dim_product and customer address information into dim_customer, rather than creating separate dimensions for each. This reduces the number of joins required for common analytical queries, making the data model simpler to work with. However, it introduces some redundancy and means changes to these attributes overwrite previous values. Customer address changes overwrite the previous values, meaning historical orders reflect the customer's current city and country rather than the location recorded at the time of the order.

## Setup
1. Clone the repo and create a virtual environment:
   python3 -m venv .venv && source .venv/bin/activate
2. Install packages: pip install -r requirements.txt
3. Copy .env.example to .env and fill in the source and warehouse details
4. Create the warehouse tables: python src/setup_warehouse.py
5. **Configure dbt's database connection:**
   - Create a `profiles.yml` file inside your local `~/.dbt/` directory.
   - Configure the PostgreSQL connection using your warehouse credentials.

   Example configuration:

   ```yaml
   retail_data_pipeline:
     target: dev
     outputs:
       dev:
         type: postgres
         host: your_host
         user: your_username
         password: your_password
         port: 5432
         dbname: your_database
         schema: analytics
         threads: 4
   ```
   Replace the placeholder values with your actual warehouse connection details. Keep your credentials private and never commit your actual `profiles.yml` file to GitHub.
   - Run `dbt debug` from your dbt project directory to verify the connection.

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
- Q1. Monthly revenue and change from the previous month
- Q2. Top 5 products by revenue in each category
- Q3. Lifetime value per customer and Gold / Silver / Bronze tier
- Q4. Payment success rate by method
- Q5. New vs returning customers per month

## Data quality
Problems found and how each was handled: docs/data_quality.md

## What I would do next

- **Track address history (SCD Type 2):** customer addresses are currently overwritten (Type 1),
  so historical sales by city reflect where customers live now. A dbt snapshot would preserve each version.
- **Schedule and monitor the pipeline:** it runs manually today. Airflow would schedule it nightly,
  and a Slack alert on failure would mean problems are seen straight away.
- **Build a dashboard:** a Tableau dashboard on the star schema would make the five
  business answers available to non-technical users.