-- Q06 CONTRIBUTION MARGIN
WITH scope AS (
 SELECT *, hour(CAST(created_at_ist AS TIMESTAMP)) AS hr FROM delivered
 WHERE CAST(created_at_ist AS TIMESTAMP)>=TIMESTAMP '2026-09-28 00:00:00'
), variable AS (
 SELECT s.*, 0.22*(gmv-discount)+delivery_fee-rider_cost_per_order-7.0 AS variable_cm
 FROM scope s JOIN read_csv_auto('data/raw/cost_rider_by_hour.csv') c ON s.hr=c.hour
), bounds AS (
 SELECT datediff('day', DATE '2026-09-28', max(CAST(created_at_ist AS DATE)))+1 AS nights FROM scope
), fixed AS (
 SELECT count(*) FILTER (WHERE night_enabled)*(SELECT nights FROM bounds)*2300.0 AS fixed_cost FROM stores
)
SELECT 'Night' AS period, count(*) AS orders, (sum(variable_cm)-(SELECT fixed_cost FROM fixed))/count(*) AS cm_per_order
FROM variable WHERE hr BETWEEN 0 AND 3
UNION ALL
SELECT 'Day', count(*), sum(variable_cm)/count(*) FROM variable WHERE hr NOT BETWEEN 0 AND 3;
