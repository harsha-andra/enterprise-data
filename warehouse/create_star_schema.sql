-- Dimensions
CREATE TABLE IF NOT EXISTS dim_users (
  user_id BIGINT PRIMARY KEY,
  signup_date DATE,
  country TEXT
);

CREATE TABLE IF NOT EXISTS dim_products (
  product_id BIGINT PRIMARY KEY,
  title TEXT,
  category TEXT
);

CREATE TABLE IF NOT EXISTS dim_time (
  date_key DATE PRIMARY KEY,
  year INT,
  month INT,
  day INT
);

-- Facts
CREATE TABLE IF NOT EXISTS fact_transactions (
  txn_id BIGSERIAL PRIMARY KEY,
  user_id BIGINT REFERENCES dim_users(user_id),
  product_id BIGINT REFERENCES dim_products(product_id),
  amount NUMERIC(10,2),
  txn_ts TIMESTAMP
);

CREATE TABLE IF NOT EXISTS fact_events (
  event_id BIGSERIAL PRIMARY KEY,
  user_id BIGINT REFERENCES dim_users(user_id),
  product_id BIGINT REFERENCES dim_products(product_id),
  event_type TEXT,
  event_ts TIMESTAMP
);

-- Aggregations written by Spark
CREATE TABLE IF NOT EXISTS agg_products_by_category (
  category TEXT,
  cnt BIGINT,
  avg_price DOUBLE PRECISION,
  avg_rating DOUBLE PRECISION,
  ingest_ts TIMESTAMP DEFAULT NOW()
);

-- Indexes for performance
CREATE INDEX IF NOT EXISTS idx_fact_txn_user ON fact_transactions(user_id);
CREATE INDEX IF NOT EXISTS idx_fact_events_user ON fact_events(user_id);
CREATE INDEX IF NOT EXISTS idx_fact_txn_ts   ON fact_transactions(txn_ts);
