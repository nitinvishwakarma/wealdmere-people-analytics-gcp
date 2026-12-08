from pathlib import Path

from google.cloud import bigquery

PROJECT_ID = "onyx-data-challenge"
DATASET_ID = "wealdmere_silver"

# BigQuery optimization: partition large fact tables by date, cluster by key filter columns
TABLE_OPTIMIZATIONS = {
    "fact_headcount_monthly": {"partition_field": "month_end_date", "cluster_fields": ["location_id", "job_id"]},
    "fact_absence": {"partition_field": "start_date", "cluster_fields": ["location_id", "shift"]},
    "fact_recruitment": {"partition_field": "opened_date", "cluster_fields": ["location_id", "job_id"]},
}


def load_silver_to_bigquery(silver_root: Path = Path("datalake/silver")) -> None:
    # Uses your gcloud ADC credentials automatically (no JSON key needed!)
    client = bigquery.Client(project=PROJECT_ID)

    for pq_path in sorted(silver_root.glob("*/*.parquet")):
        table_name = pq_path.stem
        table_id = f"{PROJECT_ID}.{DATASET_ID}.{table_name}"

        job_config = bigquery.LoadJobConfig(
            source_format=bigquery.SourceFormat.PARQUET,
            write_disposition=bigquery.WriteDisposition.WRITE_TRUNCATE,
        )

        opt = TABLE_OPTIMIZATIONS.get(table_name)
        if opt:
             # Note: TimePartitioning disabled in BigQuery Sandbox (60-day partition expiration drops historical 2024-2026 data
            job_config.clustering_fields = opt["cluster_fields"]

        with pq_path.open("rb") as f:
            load_job = client.load_table_from_file(f, table_id, job_config=job_config)

        load_job.result()  # Wait for BigQuery job to finish
        dest_table = client.get_table(table_id)
        print(f"[BQ OK] {table_id:<55} | {dest_table.num_rows:>6,} rows")


if __name__ == "__main__":
    load_silver_to_bigquery()