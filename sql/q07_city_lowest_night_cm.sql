-- Q07 CITY LOWEST NIGHT CM
WITH scope AS (
 SELECT *, hour(CAST(created_at_ist AS TIMESTAMP)) AS hr FROM delivered
 WHERE CAST(created_at_ist AS TIMESTAMP)>=TIMESTAMP '2026-09-28 00:00:00'
), night AS (
 SELECT s.city_clean, count(*) AS orders,
        sum(0.22*(gmv-discount)+delivery_fee-c.rider_cost_per_order-7.0) AS variable_cm
 FROM scope s JOIN read_csv_auto('data/raw/cost_rider_by_hour.csv') c ON s.hr=c.hour
 WHERE hr BETWEEN 0 AND 3 GROUP BY 1
), bounds AS (
 SELECT datediff('day', DATE '2026-09-28', max(CAST(created_at_ist AS DATE)))+1 AS nights FROM scope
), fixed AS (
 SELECT city_clean, count(*) FILTER (WHERE night_enabled)*(SELECT nights FROM bounds)*2300.0 AS fixed_cost
 FROM (SELECT *, CASE lower(trim(city)) WHEN 'bangalore' THEN 'Bengaluru' WHEN 'blr' THEN 'Bengaluru'
       WHEN 'bombay' THEN 'Mumbai' WHEN 'gurgaon' THEN 'Gurugram' WHEN 'hyd' THEN 'Hyderabad'
       ELSE initcap(trim(city)) END AS city_clean FROM stores)
 GROUP BY 1
)
SELECT n.city_clean AS city, (n.variable_cm-coalesce(f.fixed_cost,0))/n.orders AS night_cm_per_order
FROM night n LEFT JOIN fixed f USING(city_clean) ORDER BY night_cm_per_order LIMIT 1;
