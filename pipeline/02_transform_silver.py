from pathlib import Path

import polars as pl

# Explicit schema overrides to prevent CSV type-guessing traps
SCHEMA_OVERRIDES = {
    "dim_date": {
        "date": pl.Date,
        "year_month": pl.String,
        "month_end_date": pl.Date,
        "is_month_end": pl.Boolean,
        "is_weekday": pl.Boolean,
    },
    "dim_location": {
        "opened_date": pl.Date,
    },
    "dim_job": {
        "is_manager": pl.Boolean,
    },
    "dim_employee": {
        "hire_date": pl.Date,
        "termination_date": pl.Date,
    },
    "fact_headcount_monthly": {
        "month_end_date": pl.Date,
        "headcount_flag": pl.Boolean,
    },
    "fact_recruitment": {
        "opened_date": pl.Date,
        "filled_date": pl.Date,
    },
    "fact_absence": {
        "start_date": pl.Date,
        "end_date": pl.Date,
        "is_long_term": pl.Boolean,
        "is_open": pl.Boolean,
    },
    "fact_engagement_survey": {
        "survey_wave": pl.String,
        "wave_close_date": pl.Date,
    },
}


def get_latest_bronze_dir(bronze_root: Path = Path("datalake/bronze")) -> Path:
    partitions = sorted(bronze_root.glob("ingest_date=*"))
    if not partitions:
        raise FileNotFoundError("No Bronze partitions found. Run 01_ingest_bronze.py first.")
    return partitions[-1]


def transform_to_silver(
    bronze_root: Path = Path("datalake/bronze"),
    silver_root: Path = Path("datalake/silver"),
) -> None:
    latest_bronze = get_latest_bronze_dir(bronze_root)
    print(f"Reading from latest Bronze partition: {latest_bronze}\n")

    for csv_path in sorted(latest_bronze.glob("*.csv")):
        table_name = csv_path.stem
        overrides = SCHEMA_OVERRIDES.get(table_name, {})

        df = pl.read_csv(
            csv_path,
            encoding="utf8-lossy",
            null_values=["", "NULL", "null"],
            schema_overrides=overrides,
            try_parse_dates=False,  # Force only our explicit date columns!
        )

        # Strip any accidental whitespace from column names
        df = df.rename({c: c.strip() for c in df.columns})

        out_dir = silver_root / table_name
        out_dir.mkdir(parents=True, exist_ok=True)
        out_path = out_dir / f"{table_name}.parquet"

        df.write_parquet(out_path, compression="snappy")

        csv_kb = csv_path.stat().st_size / 1024
        pq_kb = out_path.stat().st_size / 1024
        print(f"[SILVER] {table_name:<25} | {df.height:>6,} rows | {csv_kb:>7.1f} KB CSV -> {pq_kb:>6.1f} KB Parquet")


if __name__ == "__main__":
    transform_to_silver()