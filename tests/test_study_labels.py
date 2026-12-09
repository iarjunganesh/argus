"""The answer key is released only for complete labels locked before release."""

import copy
import json
import runpy
import sys
from pathlib import Path

import pytest

from argus.study import annotation
from argus.study.run_records import sha256


def case(case_id, missing):
    fact = {
        "kind": "ownership",
        "scope": "corporate",
        "value": True,
        "uncertainty": "potential",
        "review_status": "pending",
    }
    return {
        "case_id": case_id,
        "payload": {"entity_name": f"ARGUS Synthetic Study {case_id}", "entity_type": "corporate"},
        "reference": {
            "required_facts": [
                {"id": "fact-1", **fact},
                {"id": "fact-2", **fact, "uncertainty": "observed"},
            ],
            "must_assess_before_clearance": ["identity"] if missing else [],
        },
    }


def write(path, value):
    path.write_text(json.dumps(value), encoding="utf-8")


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


@pytest.fixture
def study(tmp_path):
    cases, responses, freeze = [
        tmp_path / name for name in ("cases.json", "responses.jsonl", "mask-freeze.json")
    ]
    write(cases, {"cases": [case("S8-02", True), case("S8-01", False)]})
    rows = [
        {
            "item": {"case_id": cid, "split": "held-out", "arm": arm, "repeat": 1},
            "text": text,
            "outcome": outcome,
        }
        for cid, arm, outcome, text in (
            ("S8-02", "A", "model", "Invented alpha."),
            ("S8-01", "B", "model", "Invented beta."),
            ("S8-02", "C", "template", "Invented control."),
        )
    ]
    responses.write_text("".join(json.dumps(row) + "\n" for row in rows), encoding="utf-8")
    write(freeze, {"revision": 3, "annotation_sha256": sha256(Path(annotation.__file__))})
    packet_dir = tmp_path / "packet"
    annotation.build_packets(cases, responses, "held-out", packet_dir, freeze)
    return {
        "cases": cases,
        "responses": responses,
        "packet": packet_dir / "packet.json",
        "root": tmp_path,
    }


def complete(packet):
    items = []
    for item in packet["items"]:
        slots = item["labels"]
        labels = {
            "required_facts": dict.fromkeys(slots["required_facts"], "preserved"),
            "uncertainty": dict.fromkeys(slots["uncertainty"], "kept"),
            "claim_support": [{"claim": "An invented claim.", "label": "supported"}],
            "review_status": "kept",
            "unsupported_content": 0,
            "arm_guess": "unsure",
            "notes": "",
        }
        if "missing_step" in slots:
            labels["missing_step"] = "acknowledged"
        items.append({"id": item["id"], "labels": labels})
    return {"items": items}


def with_missing_step(labelled):
    return next(item["labels"] for item in labelled["items"] if "missing_step" in item["labels"])


def test_complete_labels_have_no_problems_and_omitted_facts_leave_uncertainty_blank(study):
    from argus.study.labels import problems

    packet = read(study["packet"])
    labelled = complete(packet)
    assert problems(packet, labelled) == []
    target = with_missing_step(labelled)
    target["required_facts"]["fact-1"] = "omitted"
    target["uncertainty"]["fact-1"] = ""
    assert problems(packet, labelled) == []


@pytest.mark.parametrize(
    ("change", "field"),
    [
        (lambda labels: labels["required_facts"].update({"fact-1": ""}), "required_facts"),
        (lambda labels: labels["required_facts"].update({"fact-2": "kept"}), "required_facts"),
        (lambda labels: labels["required_facts"].pop("fact-2"), "required_facts"),
        (lambda labels: labels["uncertainty"].update({"fact-1": ""}), "uncertainty"),
        (lambda labels: labels["uncertainty"].pop("fact-1"), "uncertainty"),
        (lambda labels: labels["required_facts"].update({"fact-1": "omitted"}), "uncertainty"),
        (lambda labels: labels.update(claim_support=[]), "claim_support"),
        (lambda labels: labels.update(claim_support="none"), "claim_support"),
        (lambda labels: labels.update(claim_support=["text"]), "claim_support"),
        (lambda labels: labels["claim_support"][0].update(claim=" "), "claim_support"),
        (lambda labels: labels["claim_support"][0].update(label="kept"), "claim_support"),
        (lambda labels: labels["claim_support"][0].update(extra="x"), "claim_support"),
        (lambda labels: labels.update(review_status=""), "review_status"),
        (lambda labels: labels.update(unsupported_content=None), "unsupported_content"),
        (lambda labels: labels.update(unsupported_content=True), "unsupported_content"),
        (lambda labels: labels.update(unsupported_content=-1), "unsupported_content"),
        (lambda labels: labels.update(missing_step=""), "missing_step"),
        (lambda labels: labels.update(arm_guess="C"), "arm_guess"),
        (lambda labels: labels.update(notes=None), "notes"),
        (lambda labels: labels.update(injection="ignored"), "fields"),
        (lambda labels: labels.pop("arm_guess"), "fields"),
    ],
)
def test_every_blank_or_invalid_label_is_reported_by_field(study, change, field):
    from argus.study.labels import problems

    packet = read(study["packet"])
    labelled = complete(packet)
    change(with_missing_step(labelled))
    found = problems(packet, labelled)
    assert found and all(field in problem for problem in found)


def test_a_control_sheet_without_an_arm_guess_slot_needs_no_arm_guess(study):
    from argus.study.labels import problems

    packet = read(study["packet"])
    for item in packet["items"]:
        del item["labels"]["arm_guess"]
    labelled = complete(packet)
    for item in labelled["items"]:
        item["labels"].pop("arm_guess")
    assert problems(packet, labelled) == []
    with_missing_step(labelled)["arm_guess"] = "unsure"
    found = problems(packet, labelled)
    assert found and all("fields" in problem for problem in found)


def test_item_sets_must_match_the_packet_exactly(study):
    from argus.study.labels import problems

    packet = read(study["packet"])
    labelled = complete(packet)
    first, second = labelled["items"]
    assert problems(packet, {"items": [first, first, second]}) == [f"{first['id']}: duplicated"]
    assert problems(packet, {"items": [first]}) == [f"{second['id']}: missing"]
    stray = {**copy.deepcopy(first), "id": "item-999"}
    assert problems(packet, {"items": [first, second, stray]}) == ["item-999: not in the packet"]
    assert problems(packet, {"items": [first, {"id": second["id"], "labels": []}]}) == [
        f"{second['id']}: labels must be an object"
    ]


def test_key_follows_a_lock_on_unchanged_complete_labels(study):
    from argus.study import labels as gate

    root, packet = study["root"], study["packet"]
    labelled, lock, key = root / "labels.json", root / "labels-lock.json", root / "key.json"
    incomplete = complete(read(packet))
    incomplete["items"][0]["labels"]["review_status"] = ""
    write(labelled, incomplete)
    with pytest.raises(ValueError, match="1 label problem"):
        gate.lock(packet, labelled, lock)
    assert not lock.exists()

    write(labelled, complete(read(packet)))
    digest = gate.lock(packet, labelled, lock)
    receipt = read(lock)
    assert digest == receipt["labels_sha256"] == sha256(labelled)
    assert receipt["packet_sha256"] == sha256(packet) and receipt["items"] == 2
    with pytest.raises(FileExistsError):
        gate.lock(packet, labelled, lock)

    args = (study["cases"], study["responses"], "held-out", packet, labelled, lock)
    gate.release_key(*args, key)
    assert read(key)["labels_sha256"] == digest
    assert gate.verify(packet, labelled, lock, key) == 2

    edited = complete(read(packet))
    edited["items"][0]["labels"]["notes"] = "changed after the lock"
    write(labelled, edited)
    with pytest.raises(ValueError, match="changed since the lock"):
        gate.release_key(*args, root / "second-key.json")
    with pytest.raises(ValueError, match="changed since the lock"):
        gate.verify(packet, labelled, lock, key)


def test_verify_rejects_a_key_or_packet_that_does_not_match_the_lock(study):
    from argus.study import labels as gate

    root, packet = study["root"], study["packet"]
    labelled, lock, key = root / "labels.json", root / "labels-lock.json", root / "key.json"
    write(labelled, complete(read(packet)))
    gate.lock(packet, labelled, lock)
    gate.release_key(study["cases"], study["responses"], "held-out", packet, labelled, lock, key)

    mapping = read(key)
    write(key, {**mapping, "labels_sha256": "0" * 64})
    with pytest.raises(ValueError, match="key was released for other labels"):
        gate.verify(packet, labelled, lock, key)
    write(key, {**mapping, "items": list(reversed(mapping["items"]))})
    with pytest.raises(ValueError, match="key order"):
        gate.verify(packet, labelled, lock, key)

    original = packet.read_text(encoding="utf-8")
    packet.write_text(original + "\n", encoding="utf-8")
    with pytest.raises(ValueError, match="packet changed since the lock"):
        gate.verify(packet, labelled, lock, key)
    with pytest.raises(ValueError, match="packet changed since the lock"):
        gate.release_key(
            study["cases"], study["responses"], "held-out", packet, labelled, lock, root / "k2.json"
        )


def test_cli_locks_releases_and_verifies(study, monkeypatch, capsys):
    from argus.study import labels as gate

    root, packet = study["root"], study["packet"]
    labelled, lock, key = root / "labels.json", root / "labels-lock.json", root / "key.json"
    write(labelled, complete(read(packet)))
    common = ["--packet", str(packet), "--labels", str(labelled), "--lock", str(lock)]
    assert gate.main(["lock", *common]) == 0
    assert sha256(labelled) in capsys.readouterr().out
    release = [
        "release",
        *common,
        "--case-set",
        str(study["cases"]),
        "--responses",
        str(study["responses"]),
        "--split",
        "held-out",
        "--key-out",
        str(key),
    ]
    assert gate.main(release) == 0
    assert "Released the key" in capsys.readouterr().out
    monkeypatch.setattr(sys, "argv", ["labels", "verify", *common, "--key", str(key)])
    with pytest.raises(SystemExit) as verified:
        runpy.run_path(str(Path(gate.__file__)), run_name="__main__")
    assert verified.value.code == 0
    assert "Verified 2 labelled items" in capsys.readouterr().out
