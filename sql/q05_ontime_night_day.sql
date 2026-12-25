-- Q05 ONTIME NIGHT DAY
SELECT CASE WHEN hour(CAST(created_at_ist AS TIMESTAMP)) BETWEEN 0 AND 3 THEN 'Night' ELSE 'Day' END AS period, 100.0*avg(CASE WHEN delivered_minutes<=promised_minutes THEN 1.0 ELSE 0.0 END) AS on_time_pct FROM delivered WHERE CAST(created_at_ist AS TIMESTAMP)>=TIMESTAMP '2026-09-28 00:00:00' GROUP BY 1 ORDER BY 1;
