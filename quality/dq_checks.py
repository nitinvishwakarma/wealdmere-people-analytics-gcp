from pathlib import Path

import polars as pl

PRIMARY_KEYS = {
    "dim_date": "date_id",
    "dim_location": "location_id",
    "dim_grade": "grade_id",
    "dim_job": "job_id",
    "dim_employee": "employee_id",
    "fact_headcount_monthly": "snapshot_id",
    "fact_recruitment": "requisition_id",
    "fact_absence": "absence_id",
    "fact_engagement_survey": "response_id",
}

FOREIGN_KEYS = [
    ("fact_headcount_monthly", "employee_id", "dim_employee", "employee_id"),
    ("fact_headcount_monthly", "location_id", "dim_location", "location_id"),
    ("fact_headcount_monthly", "job_id", "dim_job", "job_id"),
    ("fact_absence", "employee_id", "dim_employee", "employee_id"),
    ("fact_recruitment", "location_id", "dim_location", "location_id"),
    ("fact_engagement_survey", "location_id", "dim_location", "location_id"),
    ("dim_job", "grade_id", "dim_grade", "grade_id"),
]


def run_dq_checks(silver_root: Path = Path("datalake/silver")) -> None:
    tables: dict[str, pl.DataFrame] = {}
    failures: list[str] = []

    # 1. Load Silver Parquet & check non-empty + PK uniqueness
    for table_name, pk in PRIMARY_KEYS.items():
        pq_path = silver_root / table_name / f"{table_name}.parquet"
        if not pq_path.exists():
            failures.append(f"[MISSING] {pq_path} does not exist")
            continue

        df = pl.read_parquet(pq_path)
        tables[table_name] = df

        if df.height == 0:
            failures.append(f"[EMPTY] {table_name} has 0 rows")

        null_pks = df.filter(pl.col(pk).is_null()).height
        if null_pks > 0:
            failures.append(f"[NULL PK] {table_name}.{pk} has {null_pks} nulls")

        dup_pks = df.height - df.select(pk).n_unique()
        if dup_pks > 0:
            failures.append(f"[DUP PK] {table_name}.{pk} has {dup_pks} duplicates")

        print(f"[PASS] PK & non-empty: {table_name} ({df.height:,} rows, PK={pk})")

    # 2. Referential Integrity (FK checks)
    for fact_tbl, fk_col, dim_tbl, pk_col in FOREIGN_KEYS:
        if fact_tbl in tables and dim_tbl in tables:
            orphans = (
                tables[fact_tbl]
                .select(fk_col)
                .drop_nulls()
                .join(tables[dim_tbl].select(pk_col), left_on=fk_col, right_on=pk_col, how="anti")
                .height
            )
            if orphans > 0:
                failures.append(f"[ORPHAN FK] {fact_tbl}.{fk_col} -> {dim_tbl}.{pk_col}: {orphans} orphans")
            else:
                print(f"[PASS] FK: {fact_tbl}.{fk_col} -> {dim_tbl}.{pk_col}")

    # 3. Domain / Business Rule Checks
    if "fact_engagement_survey" in tables:
        survey = tables["fact_engagement_survey"]
        bad_enps = survey.filter(~pl.col("enps_score").is_between(0, 10)).height
        if bad_enps > 0:
            failures.append(f"[DOMAIN] fact_engagement_survey.enps_score out of 0-10: {bad_enps} rows")
        else:
            print("[PASS] Domain: enps_score in [0, 10]")

    if "dim_date" in tables:
        valid_periods = {"Pre-Reset", "Transition", "Post-Reset"}
        actual_periods = set(tables["dim_date"]["reset_period"].unique().to_list())
        if not actual_periods.issubset(valid_periods):
            failures.append(f"[DOMAIN] Unexpected reset_period values: {actual_periods - valid_periods}")
        else:
            print(f"[PASS] Domain: reset_period values valid {sorted(actual_periods)}")

    if failures:
        raise AssertionError("Data Quality Gate FAILED:\n" + "\n".join(failures))

    print("\nALL DATA QUALITY CHECKS PASSED!")


if __name__ == "__main__":
    run_dq_checks()