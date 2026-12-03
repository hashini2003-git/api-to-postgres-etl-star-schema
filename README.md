# Crypto Market ETL Pipeline & Star Schema Data Warehouse

An automated ETL pipeline that extracts live cryptocurrency market data from the
CoinGecko public API, cleans and transforms it with Pandas, and loads it into a
PostgreSQL data warehouse designed as a star schema. Runs end to end with one command.

**Stack:** Python, Pandas, SQLAlchemy, PostgreSQL, Docker, Apache Airflow

## Architecture

```mermaid
flowchart LR
    A[CoinGecko API] -->|extract.py| B[Raw JSON]
    B -->|transform.py| C{Validation}
    C -->|valid rows| D[dim_asset / dim_time / fact]
    C -->|bad rows| E[Quarantine]
    D -->|load.py upsert| F[(PostgreSQL)]
```

## Star Schema

- **dim_asset**: asset_key (PK), coin_id, symbol, name, market_cap_rank
- **dim_time**: time_key (PK), full_timestamp, date, hour, day_of_week, is_weekend
- **fact_market_metrics**: metric_id (PK), asset_key (FK), time_key (FK), price_usd, market_cap, volume_24h, price_change_pct_24h

## Key Design Decisions

- **Idempotent loads:** `INSERT ... ON CONFLICT DO UPDATE` with a unique
  `(asset_key, time_key)` constraint, so re-running the pipeline never creates duplicates.
- **Data quality:** rows with missing or invalid prices are separated into a quarantine set.
- **Atomic loads:** each run happens in a single transaction; a failure rolls everything back.

## How to Run

Requires Docker Desktop.

```bash
git clone https://github.com/hashini2003-git/api-to-postgres-etl-star-schema.git
cd api-to-postgres-etl-star-schema
docker compose up --build
```

## Sample Run Log

```
INFO Pipeline started
INFO Extracted 100 coins
INFO Transformed: 100 clean, 0 quarantined
INFO 100 rows loaded, 0 rows quarantined
INFO Pipeline finished
```

## Example Query

```sql
SELECT a.symbol, a.name, f.price_usd
FROM fact_market_metrics f
JOIN dim_asset a ON a.asset_key = f.asset_key
ORDER BY a.market_cap_rank
LIMIT 5;
```
## Orchestration with Airflow

The pipeline runs hourly via an Airflow DAG (`dags/crypto_etl_dag.py`) with 2 retries and a 5-minute retry delay. Airflow runs in Docker alongside the warehouse database.

```bash
docker compose up -d warehouse-db airflow
```

Airflow UI: `http://localhost:8081`

![Airflow DAG runs](docs/airflow_success.png)

## Roadmap

- [x] Schedule hourly runs with Apache Airflow
- [ ] Add unit tests for the transform step