-- Running Data Quality Checks


-- Checking for missing values
SELECT COUNT(*) AS total_rows,
COUNT(*) - COUNT(email)       AS missing_email, --15
COUNT(*) - COUNT(updated_at)       AS missing_updated_date, --0
COUNT(*) - COUNT(signup_date) AS missing_signup_date --0
FROM staging.customers;

-- Check for duplicate emails
SELECT LOWER(TRIM(email)) AS email, COUNT(*) AS copies
FROM staging.customers
GROUP BY LOWER(TRIM(email)) HAVING COUNT(*) > 1; 
--15 nulls and multiple duplicate names with different sign up dates, would need to exclude the ones with latest dates.


-- Checking for inconsistent
SELECT status, COUNT(*) FROM staging.orders GROUP BY status ORDER BY 2 DESC;
-- completed is not consistent


SELECT payment_method, COUNT(*) FROM staging.payments GROUP BY payment_method ORDER BY 2 DESC;

SELECT payment_status, COUNT(*) FROM staging.payments GROUP BY payment_status ORDER BY 2 DESC;

SELECT city, COUNT(*) FROM staging.addresses GROUP BY city ORDER BY city;

SELECT country, COUNT(*) FROM staging.addresses GROUP BY country ORDER BY country;

SELECT MIN(quantity) AS min_qty, MAX(quantity) AS max_qty,
        COUNT(*) FILTER (WHERE quantity <= 0)   AS bad_quantity,
        COUNT(*) FILTER (WHERE unit_price <= 0) AS bad_price,
        MIN(discount_pct) AS min_discount, MAX(discount_pct) AS max_discount
FROM staging.order_items;
-- change -1 order quantity into 0

SELECT COUNT(*) FILTER (WHERE unit_price < 0)          AS negative_price,
       COUNT(*) FILTER (WHERE cost_price > unit_price) AS sold_at_a_loss
FROM staging.products;
-- 0 

--Checking for values where the foreign key doesn't map to the primary key in the main tables
SELECT COUNT(*) AS orphans FROM staging.order_items oi
LEFT JOIN staging.products p ON oi.product_id = p.product_id WHERE p.product_id IS NULL
-- 0

SELECT COUNT(*) AS orphans FROM staging.order_items oi
LEFT JOIN staging.orders o ON oi.order_id = o.order_id WHERE o.order_id IS NULL
--0

SELECT COUNT(*) AS orphans FROM staging.orders o
LEFT JOIN staging.customers c ON o.customer_id = c.customer_id WHERE c.customer_id IS NULL
--0

SELECT COUNT(*) AS orphans FROM staging.payments p
LEFT JOIN staging.orders o ON p.order_id = o.order_id WHERE o.order_id IS NULL
--0

-- Checking for Incorrect Date formats
SELECT MIN(order_date) AS first_order, MAX(order_date) AS last_order,
       COUNT(*) FILTER (WHERE order_date > NOW())      AS future_orders,
       COUNT(*) FILTER (WHERE updated_at < created_at) AS updated_before_created
FROM staging.orders
-- 6 Dates in the future that needs to be flagged


-- Rows with no updated_at as the incremental load relies on COALESCE to catch these
SELECT COUNT(*) FROM staging.orders WHERE updated_at IS NULL;
-- 0
