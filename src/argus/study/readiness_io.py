"""Local evidence reads and provenance for annotation readiness artifacts."""

import json
from datetime import UTC, datetime
from pathlib import Path

from argus.study.run_records import sha256


def rows(path: Path) -> list[dict]:
    with path.open(encoding="utf-8") as stream:
        return [json.loads(line) for line in stream]


def provenance(inputs: tuple[Path, ...], modules: tuple[Path, ...]) -> dict:
    return {
        "created_at_utc": datetime.now(UTC).isoformat(),
        "inputs_sha256": {path.as_posix(): sha256(path) for path in inputs},
        "code_sha256": {path.name: sha256(path) for path in modules},
    }
