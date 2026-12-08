import hashlib
import json
import shutil
from datetime import date
from pathlib import Path


def sha256_file(path: Path) -> str:
    """Compute SHA-256 hash so we can detect duplicate/unchanged files."""
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(8192), b""):
            h.update(chunk)
    return h.hexdigest()


def count_csv_rows(path: Path) -> int:
    """Count data rows (excluding header) for audit manifest."""
    with path.open("r", encoding="utf-8-sig") as f:
        return sum(1 for _ in f) - 1


def ingest_bronze(
    source_dir: Path = Path("data"),
    bronze_root: Path = Path("datalake/bronze"),
) -> None:
    ingest_date = date.today().isoformat()
    target_dir = bronze_root / f"ingest_date={ingest_date}"
    target_dir.mkdir(parents=True, exist_ok=True)

    manifest_path = target_dir / "_manifest.json"
    existing_manifest = (
        json.loads(manifest_path.read_text(encoding="utf-8"))
        if manifest_path.exists()
        else {"ingest_date": ingest_date, "files": {}}
    )

    for csv_path in sorted(source_dir.glob("*.csv")):
        file_hash = sha256_file(csv_path)
        prev = existing_manifest["files"].get(csv_path.name)

        if prev and prev["sha256"] == file_hash:
            print(f"[SKIP] {csv_path.name} unchanged (idempotent).")
            continue

        dest_path = target_dir / csv_path.name
        shutil.copy2(csv_path, dest_path)
        rows = count_csv_rows(dest_path)

        existing_manifest["files"][csv_path.name] = {
            "rows": rows,
            "bytes": dest_path.stat().st_size,
            "sha256": file_hash,
        }
        print(f"[OK]   {csv_path.name} -> {dest_path} ({rows:,} rows)")

    manifest_path.write_text(
        json.dumps(existing_manifest, indent=2), encoding="utf-8"
    )
    print(f"\nManifest saved: {manifest_path}")


if __name__ == "__main__":
    ingest_bronze()