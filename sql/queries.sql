-- 1. Yearly revenue, profit and margin
SELECT strftime('%Y', order_date) AS year,
       ROUND(SUM(sales)) AS revenue,
       ROUND(SUM(profit)) AS profit,
       ROUND(100.0 * SUM(profit) / SUM(sales), 1) AS margin_pct
FROM orders GROUP BY year ORDER BY year;

-- 2. Profitability by category
SELECT category, ROUND(SUM(sales)) AS revenue, ROUND(SUM(profit)) AS profit,
       ROUND(100.0 * SUM(profit) / SUM(sales), 1) AS margin_pct
FROM orders GROUP BY category ORDER BY profit DESC;

-- 3. Effect of discount level
SELECT CAST(ROUND(discount * 100) AS INTEGER) AS discount_pct, COUNT(*) AS orders,
       ROUND(SUM(profit)) AS profit,
       ROUND(100.0 * SUM(profit) / SUM(sales), 1) AS margin_pct
FROM orders GROUP BY discount_pct ORDER BY discount_pct;

-- 4. Month-over-month revenue growth (CTE + window function)
WITH monthly AS (
    SELECT strftime('%Y-%m', order_date) AS month, SUM(sales) AS revenue
    FROM orders GROUP BY month
)
SELECT month, ROUND(revenue) AS revenue,
       ROUND(100.0 * (revenue / LAG(revenue) OVER (ORDER BY month) - 1), 1) AS growth_pct
FROM monthly ORDER BY month;

-- 5. Revenue share of the top 20% of customers
WITH c AS (
    SELECT customer_id, SUM(sales) AS revenue FROM orders GROUP BY customer_id
), ranked AS (
    SELECT revenue, NTILE(5) OVER (ORDER BY revenue DESC) AS quintile FROM c
)
SELECT ROUND(100.0 * SUM(CASE WHEN quintile = 1 THEN revenue ELSE 0 END) / SUM(revenue), 1)
       AS top20_share_pct
FROM ranked;
