import importlib.util
import json
from pathlib import Path


def load_module(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


ingest_mod = load_module("ingest_bronze", Path("pipeline/01_ingest_bronze.py"))


def test_sha256_changes_when_file_changes(tmp_path: Path) -> None:
    sample = tmp_path / "sample.csv"
    sample.write_text("id,name\n1,Alice\n", encoding="utf-8")
    hash1 = ingest_mod.sha256_file(sample)

    sample.write_text("id,name\n1,Bob\n", encoding="utf-8")
    hash2 = ingest_mod.sha256_file(sample)

    assert hash1 != hash2


def test_count_csv_rows_excludes_header(tmp_path: Path) -> None:
    sample = tmp_path / "rows.csv"
    sample.write_text("id,val\n1,a\n2,b\n3,c\n", encoding="utf-8-sig")
    assert ingest_mod.count_csv_rows(sample) == 3


def test_ingest_bronze_is_idempotent(tmp_path: Path) -> None:
    src = tmp_path / "data"
    bronze = tmp_path / "bronze"
    src.mkdir()
    (src / "dim_test.csv").write_text("id\n1\n2\n", encoding="utf-8")

    # First run: ingests file and writes manifest
    ingest_mod.ingest_bronze(source_dir=src, bronze_root=bronze)
    manifests = list(bronze.glob("ingest_date=*/_manifest.json"))
    assert len(manifests) == 1

    data = json.loads(manifests[0].read_text(encoding="utf-8"))
    assert data["files"]["dim_test.csv"]["rows"] == 2
    mtime_first = (manifests[0].parent / "dim_test.csv").stat().st_mtime_ns

    # Second run: unchanged file should be skipped (mtime unchanged)
    ingest_mod.ingest_bronze(source_dir=src, bronze_root=bronze)
    mtime_second = (manifests[0].parent / "dim_test.csv").stat().st_mtime_ns
    assert mtime_first == mtime_second