"""Week 3 compares three explanation arms against the same frozen cases."""

import json
from collections import Counter
from decimal import Decimal
from pathlib import Path

import pytest

from argus.agents.compliance.tools.explain_decision import ExplanationCall
from argus.study import baseline
from argus.study.run_records import sha256
from argus.study.spend import Ledger
from tests.test_study_baseline import PRICES

ROOT = Path(__file__).resolve().parents[1]
CASE_SET = ROOT / "docs/research/study-cases.json"
TEMPLATE_PATHS = (
    "src/argus/agents/compliance/tools/explain_decision.py",
    "src/argus/study/minimised.py",
)


def lines(path):
    return [json.loads(row) for row in path.read_text(encoding="utf-8").splitlines()]


@pytest.fixture
def freeze(tmp_path):
    from argus.study.matched import _source_hashes

    path = tmp_path / "freeze.json"
    path.write_text(
        json.dumps(
            {
                "case_set_sha256": sha256(CASE_SET),
                "base_commit": baseline.git("rev-parse", "HEAD"),
                "protocol_commit": baseline.git(
                    "log", "-1", "--format=%H", "--", baseline.PROTOCOL
                ),
                "snapshot_sha256": "base-and-overlay",
                "runner_files_sha256": _source_hashes(),
                "arm_b_template_files_sha256": {
                    name: sha256(ROOT / name) for name in TEMPLATE_PATHS
                },
            }
        ),
        encoding="utf-8",
    )
    return path


async def test_offline_run_plans_exact_pairs_and_writes_only_control_outputs(
    tmp_path, freeze, monkeypatch
):
    from argus.study.matched import run_matched

    def no_model():
        pytest.fail("the offline path requested a model configuration")

    monkeypatch.setattr(baseline, "_model_configuration", no_model)
    run = await run_matched(tmp_path, CASE_SET, freeze, PRICES)
    plan = json.loads((run / "plan.json").read_text(encoding="utf-8"))
    requests = lines(run / "requests.jsonl")
    responses = lines(run / "responses.jsonl")
    assert plan["planned_model_items"] == 240
    assert plan["planned_template_items"] == 24
    assert plan["planned_requests_sha256"] == sha256(run / "requests.jsonl")
    assert Counter(req["item"]["arm"] for req in requests) == {"A": 120, "B": 120, "C": 24}
    assert not any(req["sent"] for req in requests)
    assert len(responses) == 24
    assert all(row["item"]["arm"] == "C" and row["outcome"] == "template" for row in responses)
    for row in requests:
        if row["item"]["arm"] == "B":
            assert "ARGUS Synthetic Study " not in row["request"]["messages"][0]["content"]
            assert row["finding_ids"]
    analysis = json.loads((run / "manifest.json").read_text(encoding="utf-8"))
    assert analysis["progress"]["sent_model_attempts"] == 0
    assert analysis["progress"]["template_outputs"] == 24
    assert analysis["progress"]["unstarted_model_items"] == 240


async def test_modified_case_bytes_are_refused(tmp_path, freeze):
    from argus.study.matched import run_matched

    modified = tmp_path / "changed.json"
    modified.write_bytes(CASE_SET.read_bytes() + b" ")
    with pytest.raises(ValueError, match="case set hash"):
        await run_matched(tmp_path / "runs", modified, freeze, PRICES)
    assert not (tmp_path / "runs").exists()


@pytest.mark.parametrize(
    ("field", "value", "reason"),
    [
        ("base_commit", "another-base", "base commit"),
        ("protocol_commit", "another-protocol", "protocol commit"),
        ("arm_b_template_files_sha256", {}, "Arm B template files"),
        ("runner_files_sha256", {}, "runner files"),
    ],
)
async def test_mismatching_freeze_pins_are_refused(tmp_path, freeze, field, value, reason):
    from argus.study.matched import run_matched

    pins = json.loads(freeze.read_text(encoding="utf-8"))
    pins[field] = value
    freeze.write_text(json.dumps(pins), encoding="utf-8")
    with pytest.raises(ValueError, match=reason):
        await run_matched(tmp_path / "runs", CASE_SET, freeze, PRICES)
    assert not (tmp_path / "runs").exists()


@pytest.mark.parametrize(
    ("change", "reason"), [("split", "8 tuning"), ("reference", "Prepared reference")]
)
async def test_the_snapshot_must_preserve_splits_and_expected_references(
    tmp_path, freeze, change, reason
):
    from argus.study.matched import run_matched

    modified = tmp_path / "changed.json"
    records = json.loads(CASE_SET.read_text(encoding="utf-8"))
    if change == "split":
        records["cases"][0]["split"] = "held-out"
    else:
        records["cases"][0]["reference"]["review_status"] = "changed"
    modified.write_text(json.dumps(records), encoding="utf-8")
    pins = json.loads(freeze.read_text(encoding="utf-8"))
    pins["case_set_sha256"] = sha256(modified)
    freeze.write_text(json.dumps(pins), encoding="utf-8")
    with pytest.raises(ValueError, match=reason):
        await run_matched(tmp_path / "runs", modified, freeze, PRICES)


@pytest.mark.parametrize(
    ("options", "reason"),
    [
        ({"interval_seconds": -1}, "attempt interval"),
        ({"interval_seconds": float("inf")}, "attempt interval"),
        ({"max_usd": Decimal("0")}, "run spending ceiling"),
        ({"max_usd": Decimal("NaN")}, "run spending ceiling"),
        ({"execute": True, "max_usd": Decimal("6")}, "shared ledger"),
    ],
)
async def test_invalid_execution_options_leave_no_run(tmp_path, freeze, options, reason):
    from argus.study.matched import run_matched

    with pytest.raises(ValueError, match=reason):
        await run_matched(tmp_path / "runs", CASE_SET, freeze, PRICES, **options)
    assert not (tmp_path / "runs").exists()


async def test_azure_data_plane_and_unpinned_model_are_refused(tmp_path, freeze, monkeypatch):
    from argus.study.matched import run_matched

    ledger = Ledger(tmp_path / "spend.jsonl")
    monkeypatch.setenv("ARGUS_DATA_BACKEND", "azure")
    with pytest.raises(ValueError, match="local data plane"):
        await run_matched(tmp_path, CASE_SET, freeze, PRICES)
    monkeypatch.setenv("ARGUS_DATA_BACKEND", "local")
    monkeypatch.setattr(baseline, "_model_configuration", lambda: {"provider": "none"})
    with pytest.raises(ValueError, match="pinned Azure"):
        await run_matched(
            tmp_path, CASE_SET, freeze, PRICES, execute=True, ledger=ledger, max_usd=Decimal("6")
        )


@pytest.mark.parametrize("version", ["gpt-5.4-mini-2026-03-17", "other-version"])
async def test_execution_respects_run_budget_and_reported_model(
    tmp_path, freeze, monkeypatch, version
):
    from argus.study.matched import MODEL, run_matched

    ledger = Ledger(tmp_path / "spend.jsonl")
    monkeypatch.setattr(baseline, "_model_configuration", lambda: MODEL)

    async def answer(analyst, client_retries):
        assert client_retries == 0
        assert len(list((tmp_path / "run-index").glob("*.started.json"))) == 1
        return ExplanationCall(
            "Recorded output",
            "model",
            request={"messages": [{"role": "user", "content": analyst.prompt}]},
            response_model=version,
        )

    monkeypatch.setattr(baseline, "request_explanation", answer)
    run = await run_matched(
        tmp_path,
        CASE_SET,
        freeze,
        PRICES,
        execute=True,
        ledger=ledger,
        max_usd=Decimal("0.03"),
        interval_seconds=0,
    )
    manifest = json.loads((run / "manifest.json").read_text(encoding="utf-8"))
    expected = "budget_stopped" if version == "gpt-5.4-mini-2026-03-17" else "model_mismatch"
    assert manifest["status"] == expected
    assert manifest["progress"]["sent_model_attempts"] == 1
    assert manifest["progress"]["unstarted_model_items"] == 239
    assert Decimal(manifest["spend_reconciliation"]["counted_usd"]) < Decimal("0.03")


@pytest.mark.parametrize("error_kind", ["call", "unavailable"])
async def test_failures_and_unavailable_replies_keep_reservations(
    tmp_path, freeze, monkeypatch, error_kind
):
    from argus.study.matched import MODEL, run_matched

    monkeypatch.setattr(baseline, "_model_configuration", lambda: MODEL)

    async def answer(analyst, client_retries):
        request = (
            {"messages": [{"role": "user", "content": analyst.prompt}]}
            if error_kind == "call"
            else None
        )
        return ExplanationCall("fallback", "fallback", request=request, error_kind=error_kind)

    monkeypatch.setattr(baseline, "request_explanation", answer)
    run = await run_matched(
        tmp_path,
        CASE_SET,
        freeze,
        PRICES,
        execute=True,
        ledger=Ledger(tmp_path / "spend.jsonl"),
        max_usd=Decimal("0.03"),
        interval_seconds=0,
    )
    manifest = json.loads((run / "manifest.json").read_text(encoding="utf-8"))
    assert manifest["status"] == "budget_stopped"
    assert manifest["spend_reconciliation"]["matches_recorded_spend"]
    assert manifest["progress"]["sent_model_attempts"] == (1 if error_kind == "call" else 0)


def test_command_defaults_to_offline_and_reports_invalid_inputs(
    tmp_path, freeze, monkeypatch, capsys
):
    from argus.study.matched import MODEL, main

    monkeypatch.chdir(tmp_path)
    Path("cases.json").write_bytes(CASE_SET.read_bytes())
    Path("prices.json").write_text(
        '{"currency":"USD","input":0.825,"cached_input":0.0825,"output":4.95,"source":"test","checked":"2026-11-25"}',
        encoding="utf-8",
    )
    args = [
        "--out",
        "runs",
        "--case-set",
        "cases.json",
        "--freeze",
        freeze.name,
        "--prices",
        "prices.json",
    ]
    assert main(args) == 0
    assert Path(capsys.readouterr().out.strip().splitlines()[-1], "manifest.json").exists()
    assert main([*args, "--max-usd", "invalid"]) == 2
    monkeypatch.setattr(baseline, "_model_configuration", lambda: MODEL)
    assert main([*args, "--execute", "--ledger", "spend.jsonl", "--max-usd", "0.01"]) == 1
