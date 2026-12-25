-- Run from project root with DuckDB after `python -m src.analysis`.
CREATE OR REPLACE VIEW delivered AS SELECT * FROM read_csv_auto('data/processed/clean_delivered_orders.csv', header=true);
CREATE OR REPLACE VIEW linked_refunds AS SELECT * FROM read_csv_auto('data/processed/linked_refunds.csv', header=true);
CREATE OR REPLACE VIEW assignments AS SELECT * FROM read_csv_auto('data/raw/experiment_assignment.csv', header=true);
CREATE OR REPLACE VIEW stores AS SELECT * FROM read_csv_auto('data/raw/stores.csv', header=true);
CREATE OR REPLACE VIEW raw_orders AS SELECT * FROM read_csv_auto('data/raw/orders.csv', header=true);
