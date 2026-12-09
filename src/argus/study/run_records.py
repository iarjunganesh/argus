"""Local run plans, integrity hashes and write-once index entries."""

import hashlib
import json
import os
from pathlib import Path

RUN_FILES = ("plan.json", "requests.jsonl", "responses.jsonl")


def sha256(path: Path) -> str:
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def write_record(path: Path, record: dict) -> None:
    """Publish a complete record atomically without replacing an existing one."""
    temporary = path.with_suffix(".tmp")
    stream = temporary.open("x", encoding="utf-8", newline="\n")
    try:
        with stream:
            json.dump(record, stream, indent=2, ensure_ascii=False)
            stream.write("\n")
            stream.flush()
            os.fsync(stream.fileno())
        os.link(temporary, path)
    finally:
        temporary.unlink()


def index_record(run_dir: Path, event: str, record: dict, filename: str) -> None:
    # A file per event avoids interleaving writes from separate offline runs.
    directory = run_dir.parent / "run-index"
    directory.mkdir(exist_ok=True)
    write_record(
        directory / f"{run_dir.name}.{event}.json",
        {
            "run_id": run_dir.name,
            "kind": record["kind"],
            "event": event,
            "status": record["status"],
            "related_run": record["related_run"],
            "record": f"{run_dir.name}/{filename}",
            "sha256": sha256(run_dir / filename),
        },
    )


def start_run(run_dir: Path, plan: dict) -> None:
    write_record(run_dir / "plan.json", plan)
    index_record(run_dir, "started", plan, "plan.json")


def close_run(run_dir: Path, manifest: dict) -> None:
    manifest["files_sha256"] = {name: sha256(run_dir / name) for name in RUN_FILES}
    write_record(run_dir / "manifest.json", manifest)
    index_record(run_dir, "closed", manifest, "manifest.json")
