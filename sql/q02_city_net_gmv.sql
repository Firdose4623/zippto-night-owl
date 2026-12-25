-- Q02 CITY NET GMV
WITH refund_by_order AS (
 SELECT base_order_id, sum(refund_gmv_abs) AS refunded_gmv FROM linked_refunds
 WHERE CAST(created_at_ist_order AS TIMESTAMP) >= TIMESTAMP '2026-09-28 00:00:00' GROUP BY 1
)
SELECT d.city_clean AS city, sum(d.gmv) AS delivered_gmv,
       sum(coalesce(r.refunded_gmv,0)) AS refunded_gmv,
       sum(d.gmv)-sum(coalesce(r.refunded_gmv,0)) AS net_gmv
FROM delivered d LEFT JOIN refund_by_order r ON d.order_id=r.base_order_id
WHERE CAST(d.created_at_ist AS TIMESTAMP) >= TIMESTAMP '2026-09-28 00:00:00'
GROUP BY 1 ORDER BY net_gmv DESC;
