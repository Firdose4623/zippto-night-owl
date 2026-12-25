-- Q04 AOV NIGHT DAY
SELECT CASE WHEN hour(CAST(created_at_ist AS TIMESTAMP)) BETWEEN 0 AND 3 THEN 'Night' ELSE 'Day' END AS period, count(*) AS orders, avg(gmv) AS aov FROM delivered WHERE CAST(created_at_ist AS TIMESTAMP)>=TIMESTAMP '2026-09-28 00:00:00' GROUP BY 1 ORDER BY 1;
