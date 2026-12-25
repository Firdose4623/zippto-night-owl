-- Q09 REFUND RATE
WITH refunds AS (SELECT base_order_id,sum(refund_gmv_abs) AS refunded_gmv FROM linked_refunds GROUP BY 1)
SELECT CASE WHEN hour(CAST(d.created_at_ist AS TIMESTAMP)) BETWEEN 0 AND 3 THEN 'Night' ELSE 'Day' END AS period,
       sum(d.gmv) AS gmv, sum(coalesce(r.refunded_gmv,0)) AS refunded_gmv,
       100.0*sum(coalesce(r.refunded_gmv,0))/sum(d.gmv) AS refund_rate_pct
FROM delivered d LEFT JOIN refunds r ON d.order_id=r.base_order_id
WHERE CAST(d.created_at_ist AS TIMESTAMP)>=TIMESTAMP '2026-09-28 00:00:00'
GROUP BY 1 ORDER BY 1;
