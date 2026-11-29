import logging

from sqlalchemy import create_engine, text

from extract import extract_markets
from transform import transform_markets

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
log = logging.getLogger("load")

import os

DB_URL = os.getenv(
    "DB_URL", "postgresql+psycopg2://etl:etl_pass@localhost:5432/warehouse"
)


def to_records(df):
    """DataFrame eka database ekata yawanna puluwan list ekak karanawa. NaN -> None."""
    df = df.astype(object).where(df.notna(), None)
    return df.to_dict("records")


def load_data(dim_asset, dim_time, fact):
    engine = create_engine(DB_URL)

    # engine.begin(): hama deyama hari nam save wenawa, error ekak awoth hamadama cancel wenawa
    with engine.begin() as conn:
        # 1. dim_asset: nathnam insert, thiyenawanam update
        conn.execute(text("""
            INSERT INTO dim_asset (coin_id, symbol, name, market_cap_rank)
            VALUES (:coin_id, :symbol, :name, :market_cap_rank)
            ON CONFLICT (coin_id) DO UPDATE SET
                symbol = EXCLUDED.symbol,
                name = EXCLUDED.name,
                market_cap_rank = EXCLUDED.market_cap_rank
        """), to_records(dim_asset))

        # 2. dim_time: thiyenawanam kisima deyak karanna epa
        conn.execute(text("""
            INSERT INTO dim_time (time_key, full_timestamp, date, hour, day_of_week, is_weekend)
            VALUES (:time_key, :full_timestamp, :date, :hour, :day_of_week, :is_weekend)
            ON CONFLICT (time_key) DO NOTHING
        """), to_records(dim_time))

        # 3. coin_id -> asset_key lookup
        rows = conn.execute(text("SELECT coin_id, asset_key FROM dim_asset")).fetchall()
        key_map = {r[0]: r[1] for r in rows}
        fact = fact.copy()
        fact["asset_key"] = fact["coin_id"].map(key_map)
        fact = fact.drop(columns=["coin_id"])

        # 4. fact: same coin + same hour nam update karanawa
        conn.execute(text("""
            INSERT INTO fact_market_metrics
                (asset_key, time_key, price_usd, market_cap, volume_24h, price_change_pct_24h)
            VALUES
                (:asset_key, :time_key, :price_usd, :market_cap, :volume_24h, :price_change_pct_24h)
            ON CONFLICT (asset_key, time_key) DO UPDATE SET
                price_usd = EXCLUDED.price_usd,
                market_cap = EXCLUDED.market_cap,
                volume_24h = EXCLUDED.volume_24h,
                price_change_pct_24h = EXCLUDED.price_change_pct_24h
        """), to_records(fact))

    return len(fact)


if __name__ == "__main__":
    raw = extract_markets(100)
    dim_asset, dim_time, fact, quarantine = transform_markets(raw)
    loaded = load_data(dim_asset, dim_time, fact)
    log.info("%d rows loaded, %d rows quarantined", loaded, len(quarantine))