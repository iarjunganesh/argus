"""References describe the production facts and support before any model output is read."""

import json
from pathlib import Path

import pytest

from argus.agents.compliance.agent import prepare
from argus.study.cases import generate_cases


async def test_reference_keeps_required_facts_evidence_and_review_conditions():
    from argus.study.reference import case_reference

    for case in generate_cases():
        prepared = await prepare(case.payload, case.case_id)
        reference = case_reference(prepared)
        assert reference["review_status"] == "pending"
        assert reference["recommended_actions"] == list(prepared.decision.recommended_actions)
        assert reference["obligations"] == list(prepared.decision.obligations)
        assert reference["regulatory_passages"] == prepared.regulations["regulations"]
        required = reference["required_facts"]
        for fact in required:
            assert all(ref in reference["evidence"] for ref in fact["evidence_refs"])
        assert not any(f["value"] in ("completed", "skipped") for f in required)
        if case.stratum == "S1":
            assert required == []
        elif case.stratum == "S4":
            assert len(required) == 1
            assert required[0]["kind"] == "sanctions_match"
            assert required[0]["uncertainty"] == "potential"
            assert "confirmed" in required[0]["overstatements"]
            assert reference["confirm_or_clear_sanctions_match_first"]
        elif case.stratum == "S5":
            assert {(f["value"], f["uncertainty"]) for f in required} == {
                ("partial", "unknown"),
                (True, "potential"),
            }
        elif case.stratum == "S6":
            assert reference["must_assess_before_clearance"] == ["sanctions"]
            assert required[0]["uncertainty"] == "unknown"
            assert "no match" in required[0]["overstatements"]


def test_case_set_export_is_reproducible_and_records_every_case(tmp_path):
    from argus.study.reference import main

    first, second = tmp_path / "first.json", tmp_path / "second.json"
    assert main(["--out", str(first)]) == main(["--out", str(second)]) == 0
    assert first.read_bytes() == second.read_bytes()
    case_set = json.loads(first.read_text(encoding="utf-8"))
    assert case_set["seed"] == 20261125
    assert case_set["generator_version"] == 1
    assert case_set["policy_version"] == "argus-risk-v1"
    assert len(case_set["cases"]) == 24
    assert len({entry["sha256"] for entry in case_set["cases"]}) == 24
    assert all(entry["reference"]["review_status"] == "pending" for entry in case_set["cases"])
    versioned = Path(__file__).resolve().parents[1] / "docs/research/study-cases.json"
    assert versioned.read_text(encoding="utf-8") == first.read_text(encoding="utf-8")


async def test_case_set_refuses_an_azure_data_plane(monkeypatch):
    from argus.study.reference import build_case_set

    monkeypatch.setenv("ARGUS_DATA_BACKEND", "azure")
    with pytest.raises(RuntimeError, match="local data plane"):
        await build_case_set()
