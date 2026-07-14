/* ============================================================
   MetroMart Retail Sales Analytics
   Script 02: Business Insight Queries
   Each query directly answers one management question.
   ============================================================ */

-- Q1. Which products (sub-categories) generate the highest REVENUE?
SELECT
    category,
    sub_category,
    ROUND(SUM(sales)::numeric, 0)      AS total_revenue,
    COUNT(*)                            AS total_orders,
    ROUND(AVG(sales)::numeric, 0)      AS avg_order_value
FROM sales_transactions
GROUP BY category, sub_category
ORDER BY total_revenue DESC
LIMIT 10;


-- Q2. Which products generate the highest PROFIT (and best margin)?
SELECT
    category,
    sub_category,
    ROUND(SUM(profit)::numeric, 0)                         AS total_profit,
    ROUND(SUM(profit)::numeric / NULLIF(SUM(sales),0) * 100, 2) AS profit_margin_pct
FROM sales_transactions
GROUP BY category, sub_category
ORDER BY total_profit DESC
LIMIT 10;


-- Q3. Which cities / regions perform best?
SELECT
    city,
    region,
    ROUND(SUM(sales)::numeric, 0)      AS total_revenue,
    ROUND(SUM(profit)::numeric, 0)     AS total_profit,
    COUNT(DISTINCT customer_id)        AS unique_customers,
    COUNT(*)                            AS total_orders
FROM sales_transactions
GROUP BY city, region
ORDER BY total_revenue DESC;


-- Q4. Which customers spend the most? (Top 20 - VIP list for retention/loyalty targeting)
SELECT
    customer_id,
    customer_name,
    city,
    customer_segment,
    COUNT(*)                            AS total_orders,
    ROUND(SUM(sales)::numeric, 0)      AS lifetime_spend,
    ROUND(AVG(sales)::numeric, 0)      AS avg_order_value,
    MAX(order_date)                     AS last_purchase_date
FROM sales_transactions
GROUP BY customer_id, customer_name, city, customer_segment
ORDER BY lifetime_spend DESC
LIMIT 20;


-- Q5. Which months / years have the highest sales? (seasonality)
SELECT
    order_year,
    order_month,
    month_name,
    ROUND(SUM(sales)::numeric, 0)      AS monthly_revenue,
    ROUND(SUM(profit)::numeric, 0)     AS monthly_profit,
    COUNT(*)                            AS orders
FROM sales_transactions
GROUP BY order_year, order_month, month_name
ORDER BY order_year, order_month;


-- Q5b. Year-over-Year growth rate by category
WITH yearly AS (
    SELECT category, order_year, SUM(sales) AS revenue
    FROM sales_transactions
    GROUP BY category, order_year
)
SELECT
    category,
    order_year,
    revenue,
    LAG(revenue) OVER (PARTITION BY category ORDER BY order_year) AS prev_year_revenue,
    ROUND(
        (revenue - LAG(revenue) OVER (PARTITION BY category ORDER BY order_year))
        / NULLIF(LAG(revenue) OVER (PARTITION BY category ORDER BY order_year), 0) * 100
    , 2) AS yoy_growth_pct
FROM yearly
ORDER BY category, order_year;


-- Q6. Which product categories are UNDERPERFORMING?
-- (bottom by revenue AND by margin - flags candidates for discontinuation or repricing)
SELECT
    category,
    ROUND(SUM(sales)::numeric, 0)                              AS total_revenue,
    ROUND(SUM(profit)::numeric, 0)                              AS total_profit,
    ROUND(SUM(profit)::numeric / NULLIF(SUM(sales),0) * 100, 2) AS profit_margin_pct,
    RANK() OVER (ORDER BY SUM(sales) ASC)                       AS revenue_rank_ascending
FROM sales_transactions
GROUP BY category
ORDER BY total_revenue ASC;


-- Q7. Customer segment contribution (Regular / Premium / New)
SELECT
    customer_segment,
    COUNT(DISTINCT customer_id)         AS customers,
    COUNT(*)                             AS orders,
    ROUND(SUM(sales)::numeric, 0)       AS total_revenue,
    ROUND(SUM(sales)::numeric / COUNT(DISTINCT customer_id), 0) AS revenue_per_customer
FROM sales_transactions
GROUP BY customer_segment
ORDER BY total_revenue DESC;


-- Q8. Discounting impact - does higher discount actually drive more profit?
SELECT
    discount_pct,
    COUNT(*)                            AS orders,
    ROUND(SUM(sales)::numeric, 0)      AS total_revenue,
    ROUND(SUM(profit)::numeric, 0)     AS total_profit,
    ROUND(AVG(profit_margin_pct)::numeric, 2) AS avg_margin_pct
FROM sales_transactions
GROUP BY discount_pct
ORDER BY discount_pct;


-- Q9. Payment method preference by city (for payments/fintech partnership decisions)
SELECT
    city,
    payment_method,
    COUNT(*)                            AS orders,
    ROUND(SUM(sales)::numeric, 0)      AS revenue
FROM sales_transactions
GROUP BY city, payment_method
ORDER BY city, revenue DESC;


-- Q10. Day-of-week performance (staffing / promotion timing decisions)
SELECT
    day_of_week,
    COUNT(*)                            AS orders,
    ROUND(SUM(sales)::numeric, 0)      AS revenue,
    ROUND(AVG(sales)::numeric, 0)      AS avg_order_value
FROM sales_transactions
GROUP BY day_of_week
ORDER BY revenue DESC;
