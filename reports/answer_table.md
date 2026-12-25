# Mandatory business questions — answer table

All results use the official brief definitions and the cleaned data. SQL files listed in the last column reproduce the corresponding answer.

| # | Mandatory question | Answer | Query |
|---:|---|---|---|
| 1 | Delivered orders after cleaning (all 16 weeks) | 316,981 delivered orders | `sql/q01_delivered_orders.sql` |
| 2 | Net GMV by city since launch, ranked | Bengaluru: ₹32,123,771.74; Mumbai: ₹29,164,027.49; Gurugram: ₹17,017,372.66; Hyderabad: ₹16,815,852.52 | `sql/q02_city_net_gmv.sql` |
| 3 | Night-order share since launch | 16.89% | `sql/q03_night_share.sql` |
| 4 | Night and day average order value | Night ₹475.08; Day ₹575.30 | `sql/q04_aov_night_day.sql` |
| 5 | Night and day on-time percentage | Night 80.31%; Day 66.58% | `sql/q05_ontime_night_day.sql` |
| 6 | Night and day contribution margin per order | Night ₹-21.52; Day ₹97.17 per order | `sql/q06_contribution_margin.sql` |
| 7 | City with most negative night contribution margin per order | Hyderabad: ₹-52.14 per night order | `sql/q07_city_lowest_night_cm.sql` |
| 8 | Night repeat rate | 85.72% | `sql/q08_night_repeat_rate.sql` |
| 9 | Night and day refund rate | Night 2.72%; Day 1.81% | `sql/q09_refund_rate.sql` |
| 10 | Duplicate order rows removed | 3,702 rows | `sql/q10_duplicate_rows.sql` |
| 11 | Raw rows stamped in UTC | 102,224 rows | `sql/q11_utc_stamped_rows.sql` |
| 12 | Night orders per assigned user and free-delivery lift | Free delivery 0.7467; Control 0.6501; lift 14.85% | `sql/q12_experiment_lift.sql` |