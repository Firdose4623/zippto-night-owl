-- Q12 EXPERIMENT LIFT
WITH per_user AS (
 SELECT customer_id,count(*) AS night_orders FROM delivered
 WHERE CAST(created_at_ist AS TIMESTAMP)>=TIMESTAMP '2026-09-28 00:00:00'
 AND hour(CAST(created_at_ist AS TIMESTAMP)) BETWEEN 0 AND 3 GROUP BY 1
), outcomes AS (
 SELECT a.customer_id,a.experiment_group,coalesce(p.night_orders,0) AS night_orders
 FROM assignments a LEFT JOIN per_user p USING(customer_id)
), means AS (SELECT experiment_group,avg(night_orders) AS orders_per_user FROM outcomes GROUP BY 1)
SELECT max(orders_per_user) FILTER (WHERE experiment_group='free_delivery') AS free_delivery_orders_per_user,
       max(orders_per_user) FILTER (WHERE experiment_group='control') AS control_orders_per_user,
       100.0*(max(orders_per_user) FILTER (WHERE experiment_group='free_delivery')/
       max(orders_per_user) FILTER (WHERE experiment_group='control')-1) AS relative_lift_pct
FROM means;
