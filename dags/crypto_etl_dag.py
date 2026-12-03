from datetime import datetime, timedelta

from airflow import DAG
from airflow.operators.bash import BashOperator

default_args = {
    "owner": "airflow",
    "retries": 2,
    "retry_delay": timedelta(minutes=5),
}

with DAG(
    dag_id="crypto_market_etl",
    default_args=default_args,
    start_date=datetime(2026, 11, 29),
    schedule="@hourly",
    catchup=False,
    tags=["etl", "crypto"],
) as dag:

    run_pipeline = BashOperator(
        task_id="run_etl_pipeline",
        bash_command="cd /opt/airflow/etl && python pipeline.py",
    )