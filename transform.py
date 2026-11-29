from datetime import datetime, timezone

import pandas as pd

from extract import extract_markets


def transform_markets(raw_data):
    """Raw list එක ගන්නවා. dim_asset, dim_time, fact, quarantine return කරනවා."""
    df = pd.DataFrame(raw_data)

    # 1. අපිට ඕන columns විතරක් තියාගෙන, නම් වෙනස් කරනවා
    df = df[[
        "id", "symbol", "name", "market_cap_rank",
        "current_price", "market_cap", "total_volume",
        "price_change_percentage_24h",
    ]].rename(columns={
        "id": "coin_id",
        "current_price": "price_usd",
        "total_volume": "volume_24h",
        "price_change_percentage_24h": "price_change_pct_24h",
    })

    # 2. එකම coin එක දෙපාරක් ආවොත් එකක් විතරක් තියාගන්නවා
    df = df.drop_duplicates(subset="coin_id")

    # 3. නරක rows හොයනවා: coin_id නැති, මිල නැති, නැත්නම් මිල 0ට අඩු
    bad = df["coin_id"].isna() | df["price_usd"].isna() | (df["price_usd"] < 0)
    quarantine = df[bad]
    clean = df[~bad].copy()

    # 4. Symbol එක capital අකුරු කරනවා (btc -> BTC)
    clean["symbol"] = clean["symbol"].str.upper()

    # 5. dim_asset
    dim_asset = clean[["coin_id", "symbol", "name", "market_cap_rank"]]

    # 6. dim_time: දැන් වෙලාව, පැයට වට කරලා
    now = datetime.now(timezone.utc).replace(minute=0, second=0, microsecond=0)
    dim_time = pd.DataFrame([{
        "time_key": int(now.strftime("%Y%m%d%H")),   # උදා: 2026112914
        "full_timestamp": now,
        "date": now.date(),
        "hour": now.hour,
        "day_of_week": now.strftime("%A"),
        "is_weekend": now.weekday() >= 5,
    }])

    # 7. fact table
    fact = clean[[
        "coin_id", "price_usd", "market_cap", "volume_24h", "price_change_pct_24h"
    ]].copy()
    fact["time_key"] = dim_time.loc[0, "time_key"]

    return dim_asset, dim_time, fact, quarantine


if __name__ == "__main__":
    raw = extract_markets(10)
    dim_asset, dim_time, fact, quarantine = transform_markets(raw)

    print(f"{len(fact)} rows clean, {len(quarantine)} rows quarantined")
    print("\n--- dim_asset ---")
    print(dim_asset.head(3))
    print("\n--- dim_time ---")
    print(dim_time)
    print("\n--- fact ---")
    print(fact.head(3))