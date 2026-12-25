-- Q08 NIGHT REPEAT RATE
WITH counts AS (SELECT customer_id,count(DISTINCT order_id) AS night_orders FROM delivered WHERE CAST(created_at_ist AS TIMESTAMP)>=TIMESTAMP '2026-09-28 00:00:00' AND hour(CAST(created_at_ist AS TIMESTAMP)) BETWEEN 0 AND 3 GROUP BY 1) SELECT 100.0*count(*) FILTER (WHERE night_orders>=2)/count(*) AS night_repeat_rate_pct FROM counts;
