from datetime import datetime, timedelta

from airflow.operators.bash import BashOperator

from airflow import DAG

PROJECT_ROOT = "/opt/airflow/wealdmere"

default_args = {
    "owner": "data-engineering",
    "depends_on_past": False,
    "retries": 2,
    "retry_delay": timedelta(minutes=5),
}

with DAG(
    dag_id="wealdmere_people_analytics_elt",
    description="End-to-end Medallion ELT: Bronze -> Silver + DQ -> BigQuery -> dbt Gold",
    default_args=default_args,
    start_date=datetime(2026, 12, 1),
    schedule="@monthly",
    catchup=False,
    tags=["wealdmere", "people-analytics", "bigquery", "dbt"],
) as dag:

    ingest_bronze = BashOperator(
        task_id="ingest_bronze",
        bash_command=f"cd {PROJECT_ROOT} && python pipeline/01_ingest_bronze.py",
    )

    transform_silver = BashOperator(
        task_id="transform_silver",
        bash_command=f"cd {PROJECT_ROOT} && python pipeline/02_transform_silver.py",
    )

    dq_gate = BashOperator(
        task_id="data_quality_gate",
        bash_command=f"cd {PROJECT_ROOT} && python quality/dq_checks.py",
    )

    load_bigquery = BashOperator(
        task_id="load_bigquery_silver",
        bash_command=f"cd {PROJECT_ROOT} && python pipeline/03_load_bq.py",
    )

    dbt_run = BashOperator(
        task_id="dbt_run_gold",
        bash_command=f"cd {PROJECT_ROOT}/dbt_wealdmere && dbt run",
    )

    dbt_test = BashOperator(
        task_id="dbt_test_gold",
        bash_command=f"cd {PROJECT_ROOT}/dbt_wealdmere && dbt test",
    )

    ingest_bronze >> transform_silver >> dq_gate >> load_bigquery >> dbt_run >> dbt_test