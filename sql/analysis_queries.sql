-- Run after importing output/sales_cleaned.csv into a table named sales (SQLite).

-- 1. Overall KPI summary
SELECT ROUND(SUM(revenue), 2) AS total_revenue,
       ROUND(SUM(profit), 2) AS total_profit,
       COUNT(DISTINCT order_id) AS total_orders,
       ROUND(SUM(revenue) / NULLIF(COUNT(DISTINCT order_id), 0), 2) AS average_order_value,
       ROUND(100.0 * SUM(profit) / NULLIF(SUM(revenue), 0), 2) AS profit_margin_pct
FROM sales;

-- 2. Category performance
SELECT category, COUNT(DISTINCT order_id) AS orders, SUM(quantity) AS units_sold,
       ROUND(SUM(revenue), 2) AS revenue, ROUND(SUM(profit), 2) AS profit,
       ROUND(100.0 * SUM(profit) / NULLIF(SUM(revenue), 0), 2) AS margin_pct
FROM sales
GROUP BY category
ORDER BY revenue DESC;

-- 3. Regional performance
SELECT region, ROUND(SUM(revenue), 2) AS revenue, ROUND(SUM(profit), 2) AS profit
FROM sales
GROUP BY region
ORDER BY revenue DESC;

-- 4. Monthly trend
SELECT strftime('%Y-%m', date) AS year_month,
       ROUND(SUM(revenue), 2) AS revenue, ROUND(SUM(profit), 2) AS profit,
       COUNT(DISTINCT order_id) AS orders
FROM sales
GROUP BY strftime('%Y-%m', date)
ORDER BY year_month;

-- 5. Discount groups (association, not proof of cause)
SELECT discount, COUNT(DISTINCT order_id) AS orders,
       ROUND(SUM(revenue), 2) AS revenue, ROUND(SUM(profit), 2) AS profit,
       ROUND(100.0 * SUM(profit) / NULLIF(SUM(revenue), 0), 2) AS margin_pct
FROM sales
GROUP BY discount
ORDER BY discount;
