import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).parent

STEPS = [
    ("1. Ingest Bronze", [sys.executable, "pipeline/01_ingest_bronze.py"], ROOT),
    ("2. Transform Silver (Parquet)", [sys.executable, "pipeline/02_transform_silver.py"], ROOT),
    ("3. Data Quality Gate", [sys.executable, "quality/dq_checks.py"], ROOT),
    ("4. Load BigQuery Silver", [sys.executable, "pipeline/03_load_bq.py"], ROOT),
    ("5. dbt Run (Gold Marts)", ["dbt", "run"], ROOT / "dbt_wealdmere"),
    ("6. dbt Test", ["dbt", "test"], ROOT / "dbt_wealdmere"),
]


def main() -> None:
    total_start = time.perf_counter()
    for name, cmd, cwd in STEPS:
        print(f"\n{'=' * 60}\n▶ {name}\n{'=' * 60}")
        step_start = time.perf_counter()
        subprocess.run(cmd, cwd=cwd, check=True)
        print(f"✔ {name} finished in {time.perf_counter() - step_start:.2f}s")

    print(f"\n🚀 ENTIRE PIPELINE SUCCEEDED in {time.perf_counter() - total_start:.2f}s!")


if __name__ == "__main__":
    main()