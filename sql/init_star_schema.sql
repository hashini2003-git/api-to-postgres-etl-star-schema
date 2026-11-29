CREATE TABLE IF NOT EXISTS dim_asset (
    asset_key SERIAL PRIMARY KEY,
    coin_id TEXT UNIQUE NOT NULL,
    symbol TEXT,
    name TEXT,
    market_cap_rank INT
);

CREATE TABLE IF NOT EXISTS dim_time (
    time_key BIGINT PRIMARY KEY,
    full_timestamp TIMESTAMPTZ NOT NULL,
    date DATE,
    hour INT,
    day_of_week TEXT,
    is_weekend BOOLEAN
);

CREATE TABLE IF NOT EXISTS fact_market_metrics (
    metric_id SERIAL PRIMARY KEY,
    asset_key INT REFERENCES dim_asset(asset_key),
    time_key BIGINT REFERENCES dim_time(time_key),
    price_usd NUMERIC(20, 8),
    market_cap NUMERIC(24, 2),
    volume_24h NUMERIC(24, 2),
    price_change_pct_24h NUMERIC(10, 5),
    UNIQUE (asset_key, time_key)
);