"""The confirmatory set reuses the frozen design with fresh identities."""

import json
from collections import Counter
from types import SimpleNamespace

import pytest

from argus.study import cases, confirmatory


def test_case_set_has_the_prescribed_design_and_reproducible_references(tmp_path):
    path = tmp_path / "cases.json"
    assert confirmatory.main(["--out", str(path)]) == 0
    generated = json.loads(path.read_text(encoding="utf-8"))
    rows = generated["cases"]
    assert (generated["seed"], generated["design"], generated["id_offset"]) == (
        20261128,
        "confirmatory",
        3,
    )
    assert generated["generator_version"] == cases.GENERATOR_VERSION
    assert {row["case_id"] for row in rows} == {
        f"{stratum}-{ordinal:02d}" for stratum in cases.STRATA for ordinal in (4, 5, 6)
    }
    assert Counter((row["stratum"], row["split"]) for row in rows) == {
        (stratum, split): total
        for stratum in cases.STRATA
        for split, total in (("tuning", 1), ("held-out", 2))
    }
    assert len({row["sha256"] for row in rows}) == 24
    assert {row["case_id"] for row in rows if row["payload"]["entity_type"] == "individual"} == {
        "S1-05",
        "S2-05",
    }
    original_bytes = path.read_bytes()
    second = tmp_path / "replay.json"
    assert confirmatory.main(["--out", str(second)]) == 0
    assert second.read_bytes() == original_bytes
    with pytest.raises(FileExistsError):
        confirmatory.main(["--out", str(path)])
    assert path.read_bytes() == original_bytes
    for row in rows:
        reference = row["reference"]
        assert all(
            set(fact["evidence_refs"]) <= reference["evidence"].keys()
            for fact in reference["required_facts"]
        )


@pytest.mark.parametrize("configured", ["local", "azure"])
async def test_confirmatory_refuses_an_azure_data_plane(configured, monkeypatch):
    monkeypatch.setattr(confirmatory, "configured_backend", lambda: configured)
    monkeypatch.setattr(confirmatory, "get_data_plane", lambda: SimpleNamespace(backend="azure"))
    with pytest.raises(RuntimeError, match="local data plane"):
        await confirmatory.build_case_set()
