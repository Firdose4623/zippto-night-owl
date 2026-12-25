-- Q03 NIGHT SHARE
SELECT 100.0*count(*) FILTER (WHERE hour(CAST(created_at_ist AS TIMESTAMP)) BETWEEN 0 AND 3)/count(*) AS night_share_pct FROM delivered WHERE CAST(created_at_ist AS TIMESTAMP)>=TIMESTAMP '2026-09-28 00:00:00';
