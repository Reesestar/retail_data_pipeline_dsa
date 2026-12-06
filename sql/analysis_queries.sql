/* Business Case Scenerio */

-- Q1. Monthly revenue and change from the previous month
WITH monthly AS (
    SELECT DATE_TRUNC('month', d.full_date)::date AS month_start,
           SUM(f.net_amount)                      AS revenue
    FROM analytics.fact_order_items f
    JOIN analytics.dim_date d ON d.date_key = f.order_date_key
    WHERE f.order_status NOT IN ('cancelled', 'refunded')
    GROUP BY 1
)
SELECT month_start,
       revenue,
       LAG(revenue) OVER (ORDER BY month_start)                    AS previous_month,
       revenue - LAG(revenue) OVER (ORDER BY month_start)          AS change,
       ROUND(100.0 * (revenue - LAG(revenue) OVER (ORDER BY month_start))
             / NULLIF(LAG(revenue) OVER (ORDER BY month_start), 0), 1) AS pct_change
FROM monthly
ORDER BY month_start;
-- Revenue has remained on an average of 20% middle of the year, and has dropped by 97% in december compared to November, Though this is largely to due to the fact that we are only in the first week of december.

-- Q2. Top 5 products by revenue in each category
WITH product_revenue AS (
    SELECT p.category_name, p.product_name, SUM(f.net_amount) AS revenue
    FROM analytics.fact_order_items f
    JOIN analytics.dim_product p ON p.product_key = f.product_key
    WHERE f.order_status NOT IN ('cancelled', 'refunded')
    GROUP BY p.category_name, p.product_name
),
ranked AS (
    SELECT *, RANK() OVER (PARTITION BY category_name ORDER BY revenue DESC) AS rank_in_category
    FROM product_revenue
)
SELECT category_name, rank_in_category, product_name, revenue
FROM ranked
WHERE rank_in_category <= 5
ORDER BY category_name, rank_in_category;
-- We have Electric shaver, paperback novel, smart watch, canvas sneakers, tomato paste carton, blender, dumbell set, Remote control car are the products with the highest revenue in all categories.

-- Q3. Lifetime value per customer and Gold / Silver / Bronze tier
WITH lifetime AS (
    SELECT c.customer_id, c.full_name,
           COUNT(DISTINCT f.order_id) AS orders,
           SUM(f.net_amount)          AS lifetime_value
    FROM analytics.fact_order_items f
    JOIN analytics.dim_customer c ON c.customer_key = f.customer_key
    WHERE f.order_status NOT IN ('cancelled', 'refunded')
      AND c.customer_key <> 'unknown'
    GROUP BY c.customer_id, c.full_name
)
SELECT customer_id, full_name, orders, lifetime_value,
       CASE NTILE(3) OVER (ORDER BY lifetime_value DESC)
           WHEN 1 THEN 'Gold'
           WHEN 2 THEN 'Silver'
           ELSE 'Bronze'
       END AS tier
FROM lifetime
ORDER BY lifetime_value DESC;
-- Customer Halima Salami is the customer with the highest lifetime value while Kemi Onyeka is the customer with the lowest lifetime value.

-- Q4. Payment success rate by method
SELECT payment_method,
       COUNT(*)                                             AS attempts,
       COUNT(*) FILTER (WHERE payment_status = 'successful')   AS successful,
       ROUND(100.0 * COUNT(*) FILTER (WHERE payment_status = 'successful') / COUNT(*), 1) AS success_rate_pct
FROM analytics.fact_payments
GROUP BY payment_method
ORDER BY success_rate_pct DESC;
-- Payments made on delivery the ones with the highest success rate percentage while Bank transfers are the highest payment method chosen.

-- Q5. New vs returning customers per month
WITH customer_months AS (
    SELECT DISTINCT f.customer_key,
           DATE_TRUNC('month', d.full_date)::date AS month_start
    FROM analytics.fact_order_items f
    JOIN analytics.dim_date d ON d.date_key = f.order_date_key
    WHERE f.order_status NOT IN ('cancelled', 'refunded')
      AND f.customer_key <> 'unknown'
),
first_month AS (
    SELECT customer_key, MIN(month_start) AS first_order_month
    FROM customer_months
    GROUP BY customer_key
)
SELECT cm.month_start,
       COUNT(*) FILTER (WHERE cm.month_start = fm.first_order_month) AS new_customers,
       COUNT(*) FILTER (WHERE cm.month_start > fm.first_order_month) AS returning_customers
FROM customer_months cm
JOIN first_month fm ON fm.customer_key = cm.customer_key
GROUP BY cm.month_start
ORDER BY cm.month_start;
-- October 2026 is the month with the highest returning customers followed by August. While January is the month with the lowest month with no returning customers.